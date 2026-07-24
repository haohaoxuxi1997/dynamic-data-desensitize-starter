package com.desensitize.starter.annotation;

import com.desensitize.starter.core.ExperimentVariant;
import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface Desensitize {
    String[] fields();

    ExperimentVariant variant() default ExperimentVariant.FULL_CACHE;
}
