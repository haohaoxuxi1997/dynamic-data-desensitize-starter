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
