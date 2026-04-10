## Why

当前代码按功能模块组织（user/、enrollment/、verification/），每个模块内包含 Controller、Service、DTO。这种方式在模块增多时会导致包结构混乱。全局分层（controller/、service/、dto/、entity/）更符合传统 Java 项目规范，便于代码管理和团队协作。

## What Changes

- 创建全局包结构：controller/、service/、dto/、entity/、repository/、config/、common/
- 将现有按模块分散的类移动到对应的全局包中
- 更新所有类的包声明（package）
- 更新所有 import 引用
- **BREAKING**: 原有模块包（user/、enrollment/、verification/）下的文件将移动或删除

## Capabilities

### New Capabilities
- `global-package-restructure`: 全局包结构重构，将代码从模块式组织改为全局分层式组织

### Modified Capabilities
- 无（此变为纯重构，不改变业务功能）

## Impact

- 所有 Java 源文件需要移动和修改 package 声明
- IDE 项目文件（.idea/）需要更新
- API 路径不变（@RequestMapping 保持）
- 前端无需调整