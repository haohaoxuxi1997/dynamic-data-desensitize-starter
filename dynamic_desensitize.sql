/*
 Navicat Premium Dump SQL

 Source Server         : Local
 Source Server Type    : MySQL
 Source Server Version : 80012 (8.0.12)
 Source Host           : localhost:3308
 Source Schema         : dynamic_desensitize

 Target Server Type    : MySQL
 Target Server Version : 80012 (8.0.12)
 File Encoding         : 65001

 Date: 10/06/2026 14:28:56
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for sys_desensitize_rule
-- ----------------------------
DROP TABLE IF EXISTS `sys_desensitize_rule`;
CREATE TABLE `sys_desensitize_rule` (
                                        `id` bigint(20) NOT NULL AUTO_INCREMENT,
                                        `field_name` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT 'Field name / scene name, e.g. phone, idCard',
                                        `rule_script` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT 'QLExpress desensitization script',
                                        `default_level` int(11) NULL DEFAULT 1 COMMENT 'Default desensitization level',
                                        `status` tinyint(4) NULL DEFAULT 1 COMMENT '0: disabled, 1: enabled',
                                        `create_time` datetime NULL DEFAULT CURRENT_TIMESTAMP,
                                        PRIMARY KEY (`id`) USING BTREE
) ENGINE = MyISAM AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = 'Desensitization rule configuration table' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of sys_desensitize_rule
-- ----------------------------
INSERT INTO `sys_desensitize_rule` VALUES (1, 'phone', 'if(level == 0){
    return value;
}else if(level == 1){
    return value.substring(0,3)+"****"+value.substring(7);
}else{
    return "***********";
}', 1, 1, '2026-05-26 11:05:30');

-- ----------------------------
-- Table structure for sys_role_desensitize
-- ----------------------------
DROP TABLE IF EXISTS `sys_role_desensitize`;
CREATE TABLE `sys_role_desensitize` (
                                        `id` bigint(20) NOT NULL AUTO_INCREMENT,
                                        `role_code` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT 'Role code, e.g. admin/normal',
                                        `field_name` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT 'Field name',
                                        `desensitize_level` int(11) NOT NULL COMMENT 'Desensitization level: 0 plaintext, 1 semi-desensitization, 2 full desensitization',
                                        PRIMARY KEY (`id`) USING BTREE
) ENGINE = MyISAM AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE utf8mb4_general_ci COMMENT = 'Role - desensitization level mapping' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of sys_role_desensitize
-- ----------------------------
INSERT INTO `sys_role_desensitize` VALUES (1, 'admin', 'phone', 0);
INSERT INTO `sys_role_desensitize` VALUES (2, 'normal', 'phone', 1);

SET FOREIGN_KEY_CHECKS = 1;