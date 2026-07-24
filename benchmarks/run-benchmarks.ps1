[CmdletBinding()]
param(
    [string]$JMeterHome = "D:\apache-jmeter-5.6.3",
    [int[]]$Threads = @(1, 8, 32, 64),
    [int]$WarmupSeconds = 10,
    [int]$DurationSeconds = 30,
    [int]$Repetitions = 5,
    [int]$Port = 8080,
    [string]$Role = "analyst",
    [string]$ResultSet = "default",
    [string]$SpringProfile = "",
    [int]$RandomSeed = 20260724,
    [int]$MaxKeepAliveRequests = -1,
    [int]$KeepAliveTimeoutSeconds = 60,
    [switch]$SkipBuild
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$jmeter = Join-Path $JMeterHome "bin\jmeter.bat"
$testPlan = Join-Path $PSScriptRoot "jmeter\masking-benchmark.jmx"
$jmeterProperties = Join-Path $PSScriptRoot "jmeter\benchmark.properties"
$resultsRoot = Join-Path (Join-Path $repoRoot "benchmark-results") $ResultSet
$rawRoot = Join-Path $resultsRoot "raw"
$runtimeRoot = Join-Path $resultsRoot "runtime"
$jarPath = Join-Path $repoRoot "target\desensitize-spring-boot-starter-1.0.0.jar"
$pomPath = Join-Path $repoRoot "pom.xml"
$javaSettings = (& java -XshowSettings:properties -version 2>&1 | Out-String)
$javaHomeMatch = [regex]::Match($javaSettings, '(?m)^\s*java\.home\s*=\s*(.+?)\s*$')
if (-not $javaHomeMatch.Success) {
    throw "Could not resolve the real Java home from java -XshowSettings:properties."
}
$javaExecutable = Join-Path $javaHomeMatch.Groups[1].Value.Trim() "bin\java.exe"
$variants = @(
    "plain",
    "hardcoded",
    "db-interpreted",
    "db-instruction-cache",
    "rule-cache",
    "full-cache"
)

function Compress-ResultFile {
    param(
        [Parameter(Mandatory)]
        [string]$Path,
        [Parameter(Mandatory)]
        [string]$AllowedParent
    )
    $resolvedPath = [System.IO.Path]::GetFullPath($Path)
    $resolvedParent = [System.IO.Path]::GetFullPath($AllowedParent).TrimEnd('\') + '\'
    if (-not $resolvedPath.StartsWith($resolvedParent, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to compress a result outside $AllowedParent"
    }
    $compressedPath = "$resolvedPath.gz"
    $input = [System.IO.File]::OpenRead($resolvedPath)
    $output = [System.IO.File]::Create($compressedPath)
    $gzip = [System.IO.Compression.GZipStream]::new(
        $output,
        [System.IO.Compression.CompressionLevel]::Optimal
    )
    try {
        $input.CopyTo($gzip)
    } finally {
        $gzip.Dispose()
        $output.Dispose()
        $input.Dispose()
    }
    Remove-Item -LiteralPath $resolvedPath
}

function Assert-LoopbackPortAvailable {
    param(
        [Parameter(Mandatory)]
        [int]$PortNumber
    )
    $listener = [System.Net.Sockets.TcpListener]::new(
        [System.Net.IPAddress]::Loopback,
        $PortNumber
    )
    try {
        $listener.Start()
    } catch {
        throw "Port $PortNumber is already in use. Refusing to benchmark an unidentified service."
    } finally {
        $listener.Stop()
    }
}

if (-not (Test-Path -LiteralPath $jmeter)) {
    throw "JMeter executable not found: $jmeter"
}
if (-not (Test-Path -LiteralPath $javaExecutable)) {
    throw "Resolved Java executable not found: $javaExecutable"
}

New-Item -ItemType Directory -Force -Path $rawRoot, $runtimeRoot | Out-Null

if (-not $SkipBuild) {
    & (Join-Path $repoRoot "mvnw.cmd") clean package
    if ($LASTEXITCODE -ne 0) {
        throw "Maven build failed."
    }
}

if (-not (Test-Path -LiteralPath $jarPath)) {
    throw "Application jar not found: $jarPath"
}
Assert-LoopbackPortAvailable -PortNumber $Port

[xml]$pom = Get-Content -LiteralPath $pomPath -Raw
$metadata = [ordered]@{
    timestampUtc = (Get-Date).ToUniversalTime().ToString("o")
    os = (Get-CimInstance Win32_OperatingSystem).Caption
    cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name).Trim()
    logicalProcessors = (Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
    memoryBytes = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory
    java = (& java -version 2>&1 | Out-String).Trim()
    javaExecutable = $javaExecutable
    jmeter = (& $jmeter -v 2>&1 | Out-String).Trim()
    threads = $Threads
    warmupSeconds = $WarmupSeconds
    measurementSeconds = $DurationSeconds
    repetitions = $Repetitions
    role = $Role
    randomSeed = $RandomSeed
    serverMaxKeepAliveRequests = $MaxKeepAliveRequests
    serverKeepAliveTimeoutSeconds = $KeepAliveTimeoutSeconds
    database = if ($SpringProfile -eq "mysql") { "MySQL configured by application-mysql.yml" } else { "H2 2.x in-memory, MySQL compatibility mode" }
    generatorPlacement = "same host as system under test"
    springBootVersion = [string]$pom.project.parent.version
    javaTarget = [string]$pom.project.properties.'java.version'
    qlExpressVersion = [string]$pom.project.properties.'ql.express.version'
    gitCommit = (& git -C $repoRoot rev-parse HEAD | Out-String).Trim()
    gitStatus = (& git -C $repoRoot status --porcelain=v1 | Out-String).Trim()
    jarSha256 = (Get-FileHash -LiteralPath $jarPath -Algorithm SHA256).Hash.ToLowerInvariant()
    jmxSha256 = (Get-FileHash -LiteralPath $testPlan -Algorithm SHA256).Hash.ToLowerInvariant()
    runnerSha256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
    pomSha256 = (Get-FileHash -LiteralPath $pomPath -Algorithm SHA256).Hash.ToLowerInvariant()
}
$metadata | ConvertTo-Json -Depth 5 |
    Set-Content -LiteralPath (Join-Path $resultsRoot "environment.json") -Encoding utf8

$stdout = Join-Path $runtimeRoot "application.stdout.log"
$stderr = Join-Path $runtimeRoot "application.stderr.log"
$applicationArguments = @(
    "-Xms1g",
    "-Xmx1g",
    "-jar",
    $jarPath,
    "--server.port=$Port",
    "--server.tomcat.max-keep-alive-requests=$MaxKeepAliveRequests",
    "--server.tomcat.keep-alive-timeout=${KeepAliveTimeoutSeconds}s"
)
if ($SpringProfile) {
    $applicationArguments += "--spring.profiles.active=$SpringProfile"
}
$application = Start-Process $javaExecutable `
    -ArgumentList $applicationArguments `
    -RedirectStandardOutput $stdout `
    -RedirectStandardError $stderr `
    -WindowStyle Hidden `
    -PassThru

try {
    $healthy = $false
    foreach ($attempt in 1..60) {
        $application.Refresh()
        if ($application.HasExited) {
            $diagnostic = Get-Content -LiteralPath $stderr -Tail 40 -ErrorAction SilentlyContinue
            throw "Application exited before becoming healthy.`n$diagnostic"
        }
        try {
            $health = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/actuator/health" -TimeoutSec 1
            if ($health.status -eq "UP") {
                $healthy = $true
                break
            }
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }
    if (-not $healthy) {
        throw "Application did not become healthy. See $stderr"
    }
    $metadata["serverProcessId"] = $application.Id
    $metadata | ConvertTo-Json -Depth 5 |
        Set-Content -LiteralPath (Join-Path $resultsRoot "environment.json") -Encoding utf8

    foreach ($variant in $variants) {
        $warmupFile = Join-Path $runtimeRoot "warmup-$variant.jtl"
        & $jmeter -n -q $jmeterProperties -t $testPlan `
            "-Jvariant=$variant" "-Jthreads=32" "-Jramp=2" `
            "-Jduration=$WarmupSeconds" "-Jport=$Port" "-Jrole=$Role" `
            -j (Join-Path $runtimeRoot "jmeter-warmup-$variant.log") `
            -l $warmupFile
        if ($LASTEXITCODE -ne 0) {
            throw "Warm-up failed for $variant."
        }
        Compress-ResultFile -Path $warmupFile -AllowedParent $runtimeRoot
    }

    $null = Get-Random -SetSeed $RandomSeed
    $cases = @(foreach ($threadCount in $Threads) {
        foreach ($repetition in 1..$Repetitions) {
            foreach ($variant in ($variants | Sort-Object { Get-Random })) {
                [pscustomobject]@{
                    threads = $threadCount
                    repetition = $repetition
                    variant = $variant
                }
            }
        }
    })
    for ($index = 0; $index -lt $cases.Count; $index++) {
        $cases[$index] | Add-Member -NotePropertyName executionOrder -NotePropertyValue ($index + 1)
    }
    $cases |
        Select-Object executionOrder, threads, repetition, variant |
        Export-Csv -LiteralPath (Join-Path $resultsRoot "case-order.csv") -NoTypeInformation

    foreach ($case in $cases) {
        $name = "{0}-t{1:D3}-r{2:D2}" -f $case.variant, $case.threads, $case.repetition
        $jtl = Join-Path $rawRoot "$name.jtl"
        Write-Host "Running $name"
        & $jmeter -n -q $jmeterProperties -t $testPlan `
            "-Jvariant=$($case.variant)" "-Jthreads=$($case.threads)" "-Jramp=5" `
            "-Jduration=$DurationSeconds" "-Jport=$Port" "-Jrole=$Role" `
            -j (Join-Path $runtimeRoot "jmeter-$name.log") `
            -l $jtl
        if ($LASTEXITCODE -ne 0) {
            throw "Benchmark failed: $name"
        }
        Compress-ResultFile -Path $jtl -AllowedParent $rawRoot
    }
} finally {
    if ($null -ne $application -and -not $application.HasExited) {
        Stop-Process -Id $application.Id
        $application.WaitForExit()
    }
}

Write-Host "Raw benchmark data written to $rawRoot"
