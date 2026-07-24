CREATE DATABASE IF NOT EXISTS dynamic_desensitize
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dynamic_desensitize;

DROP TABLE IF EXISTS sys_role_desensitize;
DROP TABLE IF EXISTS sys_desensitize_rule;

CREATE TABLE sys_desensitize_rule (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    field_name VARCHAR(64) NOT NULL UNIQUE,
    rule_script TEXT NOT NULL,
    default_level INT NOT NULL DEFAULT 2,
    status TINYINT NOT NULL DEFAULT 1,
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE sys_role_desensitize (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    role_code VARCHAR(32) NOT NULL,
    field_name VARCHAR(64) NOT NULL,
    desensitize_level INT NOT NULL,
    UNIQUE KEY uk_role_field (role_code, field_name)
) ENGINE=InnoDB;

INSERT INTO sys_desensitize_rule(field_name, rule_script, default_level, status) VALUES
('phone', 'if(level == 0){return value;}else if(level == 1){return value.substring(0,3)+"****"+value.substring(7);}else{return "***********";}', 2, 1),
('email', 'if(level == 0){return value;}else if(level == 1){return value.substring(0,1)+"***"+value.substring(value.indexOf("@"));}else{return "***@***";}', 2, 1),
('idCard', 'if(level == 0){return value;}else if(level == 1){return "***************"+value.substring(value.length()-3);}else{return "******************";}', 2, 1);

INSERT INTO sys_role_desensitize(role_code, field_name, desensitize_level) VALUES
('admin', 'phone', 0),
('admin', 'email', 0),
('admin', 'idCard', 0),
('analyst', 'phone', 1),
('analyst', 'email', 1),
('analyst', 'idCard', 1),
('normal', 'phone', 2),
('normal', 'email', 2),
('normal', 'idCard', 2);
