# random-name-type

一个零运行时依赖的 Python 随机姓名生成库，支持中文姓名、六类国外姓名中文译名、中英日韩昵称、自定义词库，以及固定姓氏且实例内不重名的家族姓名生成。

## 功能

- 中文男性、女性和混合姓名
- 英、法、德、西、意、俄六类国外姓名中文译名
- 传统、现代、文艺、古风四种姓名风格
- 中文、英文、日文、韩文昵称
- 可爱、搞笑、网络、霸气、清新、二次元六种昵称风格
- 自定义姓氏、名字、昵称前缀与后缀
- 固定姓氏和可选辈分字的家族姓名
- 实例级随机种子，可复现生成序列
- Python 类型提示和旧版 camelCase 方法别名

## 环境要求

- Python 3.9 或更高版本
- 无运行时第三方依赖

## 安装

```bash
pip install random-name-type
```

本地开发安装：

```bash
python -m pip install -e ".[dev]"
```

## 快速开始

```python
from random_name_type import Language, NameStyle, NickStyle, RandomName

generator = RandomName()

print(generator.get_name())
print(generator.get_female_name(style=NameStyle.MODERN))
print(generator.get_male_name(include_compound_surname=False))
print(generator.get_nick_name(NickStyle.CUTE, Language.CHINESE))
print(generator.get_nick_name(NickStyle.COOL, Language.ENGLISH))
```

包内也提供默认实例：

```python
from random_name_type import random_name

print(random_name.get_name())
print(random_name.get_nick_name())
```

## 家族姓名

`FamilyNameGenerator` 固定一个姓氏，每次只生成一个名字。同一实例会记录已经生成的全名并避免重名。

```python
from random_name_type import FamilyNameGenerator, NameStyle

family = FamilyNameGenerator("张", seed=42)

father = family.generate_name(gender="male")
uncle = family.generate_name(gender="male")
daughter = family.generate_name(gender="female", style=NameStyle.MODERN)

print(father, uncle, daughter)
print(family.generated_names)
```

单姓和复姓都可以作为固定家族姓氏：

```python
family = FamilyNameGenerator("欧阳")
print(family.generate_name())
```

### 辈分字

```python
family = FamilyNameGenerator("张", seed=7)

print(family.generate_name(gender="male", generation_character="建"))
# 例如：张建国

print(
    family.generate_name(
        gender="female",
        generation_character="淑",
        generation_position="last",
    )
)
# 例如：张慧淑
```

`generation_position` 支持 `"first"` 和 `"last"`，默认是 `"first"`。当前条件下所有候选姓名均已使用时，会抛出 `NamePoolExhaustedError`。

清除实例的姓名历史：

```python
family.reset_history()
```

该操作不会重置随机序列或生成器配置。

## 国外姓名中文译名

`ForeignNameGenerator` 直接输出中文译名，不会返回英文原名。支持英语、法语、德语、西班牙语/拉美、意大利语和俄语六类姓名：

```python
from random_name_type import ForeignNameGenerator, ForeignRegion

generator = ForeignNameGenerator(ForeignRegion.ENGLISH, seed=42)

print(generator.get_name(gender="male"))
# 例如：加布里埃尔·安德森

print(generator.get_female_name())
print(generator.generate_names(3, gender="mixed"))
```

`ForeignRegion.MIXED` 会在每次生成姓名时随机选择一个具体地区，并确保名字和姓氏来自同一地区：

```python
generator = ForeignNameGenerator(ForeignRegion.MIXED)
print(generator.get_name())
```

国外译名统一使用 `名字·姓氏` 两段式格式。当前版本不生成俄语父称或西班牙语双姓。

### 国外家族译名

未传入姓氏时，`ForeignFamilyNameGenerator` 会从指定地区随机选择并固定一个中文译姓：

```python
from random_name_type import ForeignFamilyNameGenerator, ForeignRegion

family = ForeignFamilyNameGenerator(ForeignRegion.ENGLISH, seed=42)

grandfather = family.generate_name(gender="male")
father = family.generate_name(gender="male")
son = family.generate_name(gender="male")

print(grandfather, father, son)
print(family.family_name)
print(family.generated_names)
```

也可以指定中文译姓：

```python
family = ForeignFamilyNameGenerator(
    ForeignRegion.RUSSIAN,
    family_name="罗曼诺夫",
)
print(family.generate_name(gender="female"))
```

## 祖孙三代 Demo

仓库内提供了一个可直接运行的示例，同时生成：

- 内置中文古风词库生成的玄幻风格祖孙三代
- 内置国外姓名中文译名库生成的祖孙三代

同组祖孙三代共用一个姓氏，三个人的名字不会重复：

```bash
python examples/family_demo.py
```

指定随机种子可以复现相同结果：

```bash
python examples/family_demo.py --seed 42
```

## 批量生成

```python
from random_name_type import GenerateOptions, NameStyle, RandomName

generator = RandomName(seed=2026)

names = generator.generate_names(
    5,
    GenerateOptions(
        gender="female",
        include_compound_surname=False,
        style=NameStyle.LITERARY,
    ),
)

male_names = generator.generate_names(
    3,
    gender="male",
    include_compound_surname=True,
    style=NameStyle.CLASSICAL,
)

nicknames = generator.generate_nick_names(3)
```

`gender` 支持 `"male"`、`"female"` 和 `"mixed"`。

## 自定义配置

```python
from random_name_type import CustomConfig, Language, NameStyle, RandomName

config = CustomConfig(
    custom_family_names=["欧阳", "司马"],
    custom_given_names=["星辰", "月影", "风华"],
    custom_nick_headers=["超级", "终极"],
    custom_nick_foots=["大师", "高手"],
    name_style=NameStyle.CLASSICAL,
    language=Language.CHINESE,
    mix_with_default=False,
)

generator = RandomName(config, seed=1)
print(generator.get_name())
print(generator.get_nick_name())
```

- `mix_with_default=False`：提供的自定义数据替换对应默认数据池。
- `mix_with_default=True`：自定义数据追加到对应语言、风格或性别的数据池。
- 方法中显式传入的风格和语言优先于实例配置。

配置也可以使用字典，并兼容旧版 camelCase 字段：

```python
generator = RandomName(
    {
        "customFamilyNames": ["张"],
        "customGivenNames": ["明远", "清和"],
        "mixWithDefault": False,
    }
)

generator.add_custom_data({"language": "en"})
generator.reset_to_default()
```

固定家族姓氏不会被 `custom_family_names` 覆盖，但其他自定义数据仍会生效。

## 可复现随机序列

每个生成器拥有独立的随机状态。使用相同 seed 和相同调用顺序，会得到相同序列：

```python
first = RandomName(seed=42)
second = RandomName(seed=42)

assert first.generate_names(10) == second.generate_names(10)
```

## 公共 API

```python
from random_name_type import (
    CustomConfig,
    FamilyNameGenerator,
    ForeignFamilyNameGenerator,
    ForeignNameGenerator,
    ForeignRegion,
    GenerateOptions,
    Language,
    NamePoolExhaustedError,
    NameStyle,
    NickStyle,
    RandomName,
    random_name,
)
```

### RandomName

- `get_nick_header(style=None, language=None)`
- `get_nick_foot(style=None, language=None)`
- `get_nick_name(style=None, language=None)`
- `get_family_name(include_compound_surname=True)`
- `get_female_name(include_compound_surname=True, style=None)`
- `get_male_name(include_compound_surname=True, style=None)`
- `get_name(include_compound_surname=True, style=None)`
- `generate_names(count, options=None, **overrides)`
- `generate_nick_names(count, style=None, language=None)`
- `add_custom_data(config)`
- `reset_to_default()`
- `get_config()`
- `get_available_options()`

### FamilyNameGenerator

- `generate_name(gender="mixed", style=None, generation_character=None, generation_position="first")`
- `generated_names`
- `reset_history()`

### ForeignNameGenerator

- `get_name(gender="mixed", region=None)`
- `get_male_name(region=None)`
- `get_female_name(region=None)`
- `get_family_name(region=None)`
- `generate_names(count, gender="mixed", region=None)`
- `get_available_regions()`

### ForeignFamilyNameGenerator

- `generate_name(gender="mixed")`
- `family_name`
- `region`
- `generated_names`
- `reset_history()`

### 兼容方法

提供 `getName`、`getNickName`、`generateNames`、`generateNickNames`、`addCustomData`、`resetToDefault`、`generateName`、`resetHistory` 等 camelCase 别名，不会发出弃用警告。国外译名生成器也提供对应别名。

## 开发与测试

```bash
python -m pytest
python -m build
```

## 许可证

ISC License
