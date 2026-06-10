package com.desensitize.starter.vo;

import lombok.Data;
import java.io.Serializable;

@Data
public class UserInfoVO implements Serializable {
    private static final long serialVersionUID = 1L;

    // The fields you want to desensitize
    private String phone;    // Phone number
    private String email;    // Mail
    private String idCard;   // ID card
}