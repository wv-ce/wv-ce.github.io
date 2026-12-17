---
title: BUAA DB 第五章：关系数据理论
date: 2026-12-05 10:00:00
categories: [BUAA DB, 理论笔记]
tags: [BUAA DB, 关系数据理论]
description: 北航数据库系统原理第五章笔记：函数依赖、Armstrong 公理、闭包与极小依赖集、1NF～BCNF/4NF、无损连接与模式分解。
---

> 对应课件 `db_b_5.pdf`（第五章 关系数据理论）。

在数据库设计中，面对现实应用环境的数据集合，需要回答三个核心问题：**应该构造几个关系，每个关系有哪些属性构成？不同模式设计是否有好坏之分？如何保证得到好的关系模式设计？** 数据库设计理论与方法由 E-R 法（用于设计数据概念模型）和关系数据理论（用于指导关系数据模型/关系模式的规范化与优化）两部分构成，最终得到**好的数据库模式**并由 DBMS（MySQL、GaussDB 等）建立数据库以支持应用系统。

![数据库设计理论概述](image.webp)

本章主要内容：
- 关系模式设计中的问题
- 数据依赖（函数依赖、多值依赖）
- 规范化
- 模式分解理论
- 候选码的求解理论和算法

本章要阐述的问题：
1. 什么是好的关系模式设计，什么是不好的设计？
2. 什么因素影响关系模式的好坏？
3. 不同类型的数据依赖如何影响关系模式的好坏？
4. 怎样把不好的模式设计变成好的？

---

## 符号速查表

| 符号                                                                           | 含义       | 说明                                                                       |
| :--------------------------------------------------------------------------- | :------- | :----------------------------------------------------------------------- |
| $R(U, D, \text{dom}, F)$ / $R\langle U, F \rangle$                           | 关系模式     | $U$ 为属性集，$F$ 为属性间的数据依赖集合                                                 |
| $X \to Y$                                                                    | 函数依赖     | $X$ 函数确定 $Y$，或 $Y$ 函数依赖于 $X$                                             |
| $X \xrightarrow{f} Y$                                                        | 完全函数依赖   | 对任意真子集 $X' \subset X$ 均有 $X' \nrightarrow Y$                             |
| $X \xrightarrow{p} Y$                                                        | 部分函数依赖   | 存在真子集 $X' \subset X$ 使得 $X' \to Y$                                       |
| $X \xrightarrow{t} Z$                                                        | 传递函数依赖   | $X \to Y, Y \to Z$（$Y \nsubseteq X, Z \nsubseteq Y$）且 $Y \nrightarrow X$ |
| $X \to\to Y$                                                                 | 多值依赖     | 给定 $(x, z)$ 时 $Y$ 的值集仅决定于 $x$ 而与 $z$ 无关                                  |
| $F^+$                                                                        | 函数依赖集闭包  | 为 $F$ 所逻辑蕴涵的函数依赖全体                                                       |
| $X_F^+$                                                                      | 属性集闭包    | $\{A \mid X \to A \text{ 能由 } F \text{ 根据 Armstrong 公理导出}\}$             |
| $F_m$                                                                        | 极小函数依赖集  | 最小依赖集 / 最小覆盖                                                             |
| $\rho = \{R_1\langle U_1, F_1 \rangle, \dots, R_k\langle U_k, F_k \rangle\}$ | 关系模式分解   | $U = \bigcup_{i=1}^k U_i$，$F_i$ 为 $F$ 在 $U_i$ 上的投影                       |
| $m_\rho(r) = \mathop{\bowtie}\limits_{i=1}^k \Pi_{R_i}(r)$                   | 投影自然连接   | 检验无损连接性的还原关系                                                             |
| $\mathrel{=\!\!\vert\!\!\Rightarrow}$                                        | 逻辑推演（蕴涵） | 表示由前件或依赖集推演出结论                                                           |

---

## 一、关系模式设计中的问题与数据依赖

### 1.1 关系模式设计中的问题

例：为学校设计一个关系数据库，管理的信息包括学生学号、选修课程名称、成绩、所在系以及系主任名。

现实世界的语义：
- 一个系有若干个学生，但一个学生只属于一个系；
- 一个系只有一名系主任；
- 一个学生可以选修多门课程，每门课程可有若干学生选修；
- 每个学生学习每门课程有一个成绩。

若设计单一关系模式：

$$\text{UN}(S\#, CN, G, SDN, MN)$$

其中：$S\#$ — 学号，$CN$ — 课程名，$G$ — 成绩，$SDN$ — 系名，$MN$ — 系负责人；主码为 $(S\#, CN)$。

对 $\text{UN}$ 进行操作时存在的问题：
1. 插入：插入异常！（如新建了一个系但暂无学生选课时，无法插入系及系主任信息。）
2. 删除：删除异常！（如删除某学生的选课记录时，若该生是某系唯一学生，则所在系及系主任信息也随之删除。）
3. 修改：数据冗余大，修改异常！（同一学生的系名、系主任及同一系的系主任在多条选课记录中重复存储，修改系主任时需改动所有相关元组，否则产生不一致。）

因此，$\text{UN}$ 是“**不好**”的关系模式！

将学生管理数据库改用如下分解设计：
- $\text{SD}(\underline{S\#\relax}, SDN)$
- $\text{SG}(\underline{S\#, CN}, G)$
- $\text{DM}(\underline{SDN}, MN)$

$\text{SD}$、$\text{SG}$、$\text{DM}$ **不会发生插入异常和删除异常，冗余最少**，是**好的**数据库模式！

### 1.2 问题的分析与数据依赖的概念

是什么因素决定了关系模式的好坏？因素：关系内部属性之间的约束关系。

![关系模式问题分析对比](image-1.webp)

关系模式的形式化定义为 $R(U, D, \text{dom}, F)$（在规范化理论中常简记为 $R\langle U, F \rangle$）。

- 数据依赖：**一个关系内部属性值之间相互依赖又相互制约**的关系。如：
  $$S\# \to SDN, \quad SDN \to MN, \quad (S\#, CN) \to SDN$$
- 数据依赖有许多种类型，其中最重要的有两种：
  - **函数依赖**（Functional Dependency）
  - **多值依赖**（Multivalued Dependency）

通过关系的规范化，借助关系数据理论中的数据依赖概念与公理、范式理论（规范的标准）和模式分解方法，可以将不好的关系模式转化为好的关系模式。

![关系数据理论与数据依赖总体框架](image-2.webp)

---

## 二、函数依赖

### 2.1 函数依赖的定义与相关术语

#### 1. 函数依赖的定义
设 $R(U)$ 是属性集 $U$ 上的关系模式，$X, Y$ 是 $U$ 的子集。$r$ 是 $R$ 的任意一个具体关系，$t, s$ 是 $r$ 中任意两个元组。如果 $t[X] = s[X]$，则 $t[Y] = s[Y]$，那么称“**$X$ 函数确定 $Y$**”或“**$Y$ 函数依赖于 $X$**”，记作：

$$X \to Y$$

函数依赖 $X \to Y$ 也可等价定义为：对于 $X$ 的每个具体值，$Y$ 有唯一的值与之对应（如同函数 $y = f(x)$），则称“**$X$ 函数确定 $Y$**”或“**$Y$ 函数依赖于 $X$**”。

![函数映射视角下的函数依赖](image-3.webp)

以关系 $\text{UN}$ 的具体实例为例，可以直观观察到 $\text{SDN} \to \text{MN}$、$S\# \to \text{SDN}$、$S\# \to \text{MN}$ 以及 $(S\#, CN) \to G$ 等函数依赖关系：

![UN具体关系实例中的函数依赖](image-4.webp)

#### 2. 相关术语
- **平凡与非平凡的函数依赖**：对于函数依赖 $X \to Y$，若 $Y \subseteq X$，则称 $X \to Y$ 是**平凡的函数依赖**；若 $Y \nsubseteq X$，则称 $X \to Y$ 是**非平凡的函数依赖**。
- **决定因素**：对于函数依赖 $X \to Y$，$X$ 叫做**决定因素**。

#### 3. 函数依赖的进一步说明
1. **函数依赖是语义范畴的概念**：只能根据语义来确定一个函数依赖，而不能形式化证明一个函数依赖成立。
2. **函数依赖是不随时间而变的**：若关系 $R$ 具有函数依赖 $X \to Y$，那么虽然关系 $R$ 随时间而变化，但 $X \to Y$ 不变。

例如，在某时刻关系 $S$ 中似乎没有同名学生（看似满足 $SN \to S\#$），但到另一时刻的关系 $S'$ 中可能出现重名学生（或根据现实语义学生允许重名）：

| 关系 $S$ | $S\#$ | $SN$ | $SA$ | $SD$ | 关系 $S'$ | $S\#$ | $SN$ | $SA$ | $SD$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 元组 1 | s80601 | 李勇 | 20 | CS | 元组 1 | s90601 | 王姗 | 19 | CS |
| 元组 2 | s80201 | 刘晨 | 19 | IS | 元组 2 | s90201 | 章文 | 19 | IS |
| 元组 3 | s80305 | 王敏 | 18 | MA | 元组 3 | s90301 | 李峰 | 20 | MA |
| 元组 4 | s80202 | 张立 | 19 | IS | 元组 4 | s90202 | 王子涵 | 18 | IS |

{% note primary %}
不能仅凭某个当前关系实例中的数据分布（例如某时刻无重名）就断定函数依赖 $SN \to S\#$ 成立；必须依据现实世界的业务语义来判定。
{% endnote %}

#### 4. 函数依赖与属性间的联系类型
- **$1:1$（一对一）联系**（如：学生的学号与身份证号）：若 $X$ 与 $Y$ 是 $1:1$，则 $X \to Y$ 且 $Y \to X$。
- **$1:m$（一对多）联系**（如：学生所在系的系名与学号）：若 $X$ 与 $Y$ 是 $1:m$，则只存在 $Y \to X$。
- **$n:m$（多对多）联系**（如：学号与课程名）：若 $X$ 与 $Y$ 是 $n:m$，则 $X$ 与 $Y$ 之间不存在函数依赖。

### 2.2 三种函数依赖

1. **完全函数依赖与部分函数依赖**：
   - 定义：在 $R(U)$ 中，如果 $X \to Y$，且对于任意 $X$ 的真子集 $X'$，都有 $X' \nrightarrow Y$，则称 $Y$ 对 $X$ **完全函数依赖**，记作：
     $$X \xrightarrow{f} Y$$
     **否则**称为 $Y$ 对 $X$ **部分函数依赖**，记作：
     $$X \xrightarrow{p} Y$$
2. **传递函数依赖**：
   - 定义：在 $R(U)$ 中，如果 $X \to Y$，$Y \to Z$（$Y \nsubseteq X$，$Z \nsubseteq Y$），且 $Y \nrightarrow X$，则称 $Z$ 对 $X$ **传递函数依赖**，记作：
     $$X \xrightarrow{t} Z$$

{% note info %}
传递函数依赖的定义中必须要求 $Y \nrightarrow X$。若 $Y \to X$，则实质上 $X \leftrightarrow Y$，此时 $Z$ 直接函数依赖于 $X$，而非传递函数依赖。
{% endnote %}

例：关系 $\text{UN}(S\#, CN, G, SDN, MN)$ 中，根据现实世界语义，属性之间函数依赖关系如下：
- $S\# \xrightarrow{f} SDN$
- $SDN \xrightarrow{f} MN$
- $(S\#, CN) \xrightarrow{f} G$
- $S\# \xrightarrow{t} MN$
- $(S\#, CN) \xrightarrow{p} SDN$

### 2.3 关系键的形式定义

- 候选码（键）与主码（键）：
  - 定义：设 $K$ 为 $R\langle U, F \rangle$ 中的属性或属性组合，若 $K \xrightarrow{f} U$，则称 $K$ 为 $R$ 的**候选码**。若候选码多于一个，则选定其中的一个作为**主码**。
  - 码的性质：
    - **唯一性**：唯一地标识关系中的元组。
    - **最小性**：若抽去主码（候选码也满足）中的任意一属性，则主码将失去标识的唯一性。
- 主属性与非主属性：
  - 包含在任何一个候选码中的属性，叫**主属性**；
  - 不包含在任何码中的属性称为**非主属性**。
- 外部码：
  - 定义：关系模式 $R$ 中属性或属性组 $X$ 并非 $R$ 的码，但 $X$ 是另一个关系模式的码，则称 $X$ 是 $R$ 的外码。
  - 例：在 $\text{SD}(\underline{S\#\relax}, SDN)$、$\text{SG}(\underline{S\#, CN}, G)$、$\text{DM}(\underline{SDN}, MN)$ 中，$SDN$ 在 $\text{SD}$ 中不是码，但它是 $\text{DM}$ 的码，因此 $SDN$ 是 $\text{SD}$ 的外码；同理，$S\#$ 是 $\text{SG}$ 的外码（但同时是 $\text{SG}$ 主码的一部分）。

---

## 三、函数依赖公理系统

### 3.1 函数依赖的逻辑蕴涵与闭包

- 逻辑蕴涵：关系模式 $R\langle U, F \rangle$ 中，$X, Y$ 是 $R$ 的属性集合，如果**从 $F$ 中的函数依赖能够推出 $X \to Y$**，则称 **$F$ 逻辑蕴涵 $X \to Y$**。
- 函数依赖集 $F$ 的闭包：在关系模式 $R\langle U, F \rangle$ 中，为 $F$ 所逻辑蕴涵的函数依赖的全体称作 **$F$ 的闭包**，记作 $F^+$。

### 3.2 Armstrong 公理系统及其正确性

对于 $R\langle U, F \rangle$，有如下三条基本公理：
- **A1 自反律**：若 $Y \subseteq X \subseteq U$，则 $X \to Y$ 为 $F$ 所蕴涵。
- **A2 增广律**：若 $X \to Y$ 为 $F$ 所蕴涵，且 $Z \subseteq U$，则 $XZ \to YZ$ 为 $F$ 所蕴涵。
- **A3 传递律**：若 $X \to Y$，$Y \to Z$ 为 $F$ 所蕴涵，则 $X \to Z$ 为 $F$ 所蕴涵。

#### ~~公理系统的正确性证明~~
对 $R\langle U, F \rangle$ 的任一关系 $r$ 中任意两个元组 $t, s$：
- **证明自反律**（若 $Y \subseteq X$，则 $X \to Y$）：若 $t[X] = s[X]$ 且 $Y \subseteq X$，则 $t[Y] = s[Y]$，故 $X \to Y$。
- **证明增广律**（若 $X \to Y$，则 $XZ \to YZ$）：若 $t[XZ] = s[XZ]$，则 $t[Z] = s[Z]$ 且 $t[X] = s[X]$；又因 $X \to Y$，可得 $t[Y] = s[Y]$；结合 $t[Z] = s[Z]$ 得 $t[YZ] = s[YZ]$，故 $XZ \to YZ$。

![自反律与增广律正确性推理图](image-5.webp)

- **证明传递律**（若 $X \to Y, \, Y \to Z$，则 $X \to Z$）：若 $t[X] = s[X]$，由于 $X \to Y$ 得 $t[Y] = s[Y]$；又因 $Y \to Z$ 得 $t[Z] = s[Z]$，故 $X \to Z$。

![传递律正确性推理图](image-6.webp)

### 3.3 Armstrong 公理的推论

由 Armstrong 公理系统得到的三条推理规则：
- **合并规则**：由 $X \to Y$，$X \to Z$，有 $X \to YZ$。
- **伪传递规则**：由 $X \to Y$，$WY \to Z$，有 $WX \to Z$。
- **分解规则**：由 $X \to Y$ 及 $Z \subseteq Y$，有 $X \to Z$。

从合并规则和分解规则得出如下定理：
- 定理 1：
  $$X \to A_1 A_2 \dots A_k \text{ 成立} \iff X \to A_i \text{ 成立 } (i = 1, 2, \dots, k)$$

### 3.4 属性集的闭包与计算

#### 1. 定义与判定定理
- **属性集 $X$ 关于函数依赖集 $F$ 的闭包**：在 $R\langle U, F \rangle$ 中，$X \subseteq U$，
  $$X_F^+ = \{A \mid X \to A \text{ 能由 } F \text{ 根据 Armstrong 公理导出}\}$$
  称 $X_F^+$ 为属性集 $X$ 关于函数依赖集 $F$ 的闭包。
- 定理：
  $$X \to Y \text{ 能够由 } F \text{ 根据 Armstrong 公理导出} \iff Y \subseteq X_F^+$$

#### 2. 求 $X_F^+$ 的算法
$$
\begin{array}{l}
\textbf{Input: } X, \, F \\
\textbf{Output: } X_F^+ \\
X_F^+ := X; \\
\textbf{do} \\
\quad \textbf{for any } A \subseteq X_F^+ \textbf{ do} \\
\quad\quad \textbf{if } \text{在 } F \text{ 中存在函数依赖 } A \to B \\
\quad\quad\quad \textbf{then } X_F^+ := X_F^+ \cup B \\
\textbf{while } (X_F^+ \text{ 发生变化且 } X_F^+ \neq U)
\end{array}
$$

#### 3. 计算示例

示例 1：$R\langle U, F \rangle$，$U = (A, B, C, D, E)$，$F = \{AB \to C, \, B \to D, \, C \to E, \, CE \to B, \, AC \to B\}$，计算 $(AB)_F^+$。

| 步骤 | 所用依赖 | $(AB)_F^+$ |
| :--- | :--- | :--- |
| 初始 | — | $AB$ |
| 1 | $AB \to C$ | $ABC$ |
| 2 | $B \to D$ | $ABCD$ |
| 3 | $C \to E$ | $ABCDE$ |

结论：$(AB)_F^+ = ABCDE$。

示例 2：$R\langle U, F \rangle$，$U = (A, B, C, G, H, I)$，$F = \{A \to B, \, A \to C, \, CG \to H, \, CG \to I, \, B \to H\}$，计算 $(AG)_F^+$。

| 步骤 | 所用依赖 | $(AG)_F^+$ |
| :--- | :--- | :--- |
| 初始 | — | $AG$ |
| 1 | $A \to B$ | $AGB$ |
| 2 | $A \to C$ | $AGBC$ |
| 3 | $CG \to H$ | $AGBCH$ |
| 4 | $CG \to I$ | $AGBCHI$ |

结论：$(AG)_F^+ = AGBCHI$。

示例 3：$R\langle U, F \rangle$，$U = (A, B, C, D, E, G)$，$F = \{A \to E, \, BE \to AG, \, CE \to A, \, G \to D\}$，计算 $(AB)_F^+$。

| 步骤 | 所用依赖 | $(AB)_F^+$ |
| :--- | :--- | :--- |
| 初始 | — | $AB$ |
| 1 | $A \to E$ | $ABE$ |
| 2 | $BE \to AG$ | $ABEG$ |
| 3 | $G \to D$ | $ABEGD$ |

结论：$(AB)_F^+ = ABEGD$。

### 3.5 Armstrong 公理系统的有效性与完备性

Armstrong 公理系统是有效的，完备的：
- **有效性**：指由 $F$ 出发根据 Armstrong 公理推导出来的每个函数依赖一定在 $F$ 所蕴含的函数依赖的全体之中。（由 Armstrong 公理系统的正确性得到证明。）
- **完备性**：$F$ 所蕴含的函数依赖的全体中的每一个函数依赖，必定可以由 $F$ 根据 Armstrong 公理导出。

#### ~~Armstrong 公理完备性证明~~（逆否命题构造法）
- **证明目标（逆否命题）**：若 $X \to Y$ 不能用 Armstrong 公理从 $F$ 中导出，那么它必然不被 $F$ 逻辑蕴涵。也就是说，对于 $R\langle U, F \rangle$，存在一个具体关系 $r$，使得 $F$ 中所有的函数依赖都满足 $r$，而不能用公理推出的 $X \to Y$ 不满足 $r$，即 $X \to Y$ 不被 $F$ 逻辑蕴涵。

  {% note danger %}
**课件勘误**：课件这里主宾反了，应该是对于任意 $R\langle U, F \rangle$（$R$ 是一个关系模式）和 $U$ 上任意一个不能用 Armstrong 公理导出的函数依赖 $X \to Y$，可构造一个具体关系 $r$，满足 $F$ 中所有的函数依赖，而不满足 $X \to Y$，即 $X \to Y$ 不被 $F$ 逻辑蕴涵。
  {% endnote %}

- **构造关系 $r$**：设 $X \to Y$ 不能用 Armstrong 公理导出，建立仅包含两个元组 $t, s$ 的关系 $r$：

  | 元组 | $X_F^+$ | $U - X_F^+$ |
  | :--- | :--- | :--- |
  | $t$ | $11 \dots 1$ | $00 \dots 0$ |
  | $s$ | $11 \dots 1$ | $11 \dots 1$ |

  这里的 $X_F^+$ 是指所有能从 $X$ 出发，用 Armstrong 公理和 $F$ 推出来的属性。

需要证明两件事：（1）在 $r$ 中 $F$ 的所有函数依赖都成立；（2）在 $r$ 中，$X \to Y$ 不能成立。

（1）证明在 $r$ 中，$F$ 的所有函数依赖都成立：
设 $V \to W$ 是 $F$ 中任一函数依赖，则有下列两种情况：
- a) $V \subseteq X_F^+$。因为 $V \subseteq X_F^+$，所以有 $X \to V$；由于 $V \to W$，于是 $X \to W$ 成立，所以 $W \subseteq X_F^+$。因为 $r$ 中 $X_F^+$ 的值全相等，所以 $V \to W$ 在 $r$ 上成立。
- b) $V \nsubseteq X_F^+$。如果 $V$ 不完全属于 $X_F^+$，则 $V$ 在两元组 $t$ 和 $s$ 上的属性值必不相等，从而前件不等，故 $V \to W$ 在 $r$ 上成立。

![完备性证明第一部分V的三种分布](image-7.webp)

因此，在关系 $r$ 中，$F$ 的任一函数依赖都成立。

（2）在 $r$ 中，$X \to Y$ 不能成立：
因为 $X \to Y$ 不能用公理从 $F$ 推出，则 $Y \nsubseteq X_F^+$，而 $X \subseteq X_F^+$。那么 $r$ 中元组 $t, s$ 在 $X$ 上的值相等，而在 $Y$ 上的值不等，则 $X \to Y$ 在 $r$ 上不成立，即 $X \to Y$ 不被 $F$ 逻辑蕴涵。

![完备性证明第二部分X与Y的分布](image-8.webp)

**结论**：凡不能用公理推出的函数依赖都不被 $F$ 逻辑蕴涵，即凡是 $F$ 逻辑蕴涵的函数依赖都能用 Armstrong 公理从 $F$ 导出——Armstrong 公理是完备的。

### 3.6 函数依赖集等价与最小依赖集

#### 1. 函数依赖集等价与覆盖
- 对于函数依赖集 $F, G$，若 $F^+ = G^+$，则称 $F$ 与 $G$ 等价。
- 如果 $F$ 和 $G$ 等价，则称 $F$ 覆盖 $G$，同时 $G$ 也覆盖 $F$。
- 等价充要条件：$F^+ = G^+ \iff F \subseteq G^+, \, G \subseteq F^+$。

#### 2. 函数依赖集的最小依赖集
- 定义：若函数依赖集 $F$ 满足下列条件，则称 $F$ 为一个**极小函数依赖集**，也称为**最小依赖集**或**最小覆盖**（记作 $F_m$）：
  1. $F$ 中任一函数依赖 $X \to A$，$A$ 必是单属性。（**右部单属性化**）
  2. $F$ 中不存在这样的函数依赖 $X \to A$，使得 $F$ 与 $F - \{X \to A\}$ 等价。（**没有多余的 FD**（Functional Dependency 函数依赖））
  3. $F$ 中不存在这样的函数依赖 $X \to A$，在 $X$ 中有真子集 $Z$，使得 $F$ 与 $(F - \{X \to A\}) \cup \{Z \to A\}$ 等价。（**每个 FD 左部没有多余属性**）
    （常见约定中，集合的差（$-$）与并（$\cup$）优先级相同）

#### 3. 函数依赖集 $F$ 的极小化处理
- **定理**：每个函数依赖集 $F$ 均等价于一个极小函数依赖集 $F_m$，此 $F_m$ 为 $F$ 的最小依赖集。
- **$F$ 的极小化算法**：
  1. 逐个检查 $F$ 中各函数依赖 $\text{FD}_i: X \to Y$，若 $Y = A_1 A_2 \dots A_k$（$k \ge 2$），则用 $\{X \to A_i \mid i = 1, 2, \dots, k\}$ 代替 $X \to Y$。
  2. 逐个检查 $F$ 中各函数依赖 $X \to A$，设 $X = B_1 \dots B_m$，逐个考查 $B_i$，若 $A \in (X - \{B_i\})_F^+$，则以 $(X - \{B_i\})$ 取代 $X$。直到 $F$ 不再改变。
  3. 逐个检查 $F$ 中各函数依赖 $X \to A$，令 $G = F - \{X \to A\}$，若 $A \in X_G^+$，则从 $F$ 中去掉该函数依赖，直到 $F$ 不再改变。

{% note success %}
最小依赖集 $F_m$ 并不唯一，不同依赖的消去顺序可能导致得到不同的等价极小覆盖。
{% endnote %}

#### 4. 极小化示例
- 示例 1：$F = \{A \to B, \, B \to A, \, A \to C, \, B \to C\}$，求 $F_m$。
  - $F_m = \{A \to B, \, B \to A, \, B \to C\}$ 或者 $F_m = \{A \to B, \, B \to A, \, A \to C\}$。
- 示例 2：$F = \{C \to A, \, A \to G, \, CG \to B, \, B \to A\}$，求 $F_m$。
  - 第 2 步考查 $CG \to B$：$C_F^+ = C A G B$ 包含 $G$，说明 $G$ 多余，$CG \to B$ 化简为 $C \to B$；
  - 第 3 步考查 $C \to A$：令 $G = \{A \to G, \, C \to B, \, B \to A\}$，$C_G^+ = CBAG$ 包含 $A$，删去 $C \to A$；
  - 最终得 $F_m = \{A \to G, \, C \to B, \, B \to A\}$。

---

## 四、规范化与范式理论

### 4.1 范式的概念与 1NF

- 如果一个关系满足某个指定的约束集，则称它属于某种特定的**范式**（Normal Form）。
- 满足最低要求约束的称为**第一范式**，简称 **1NF**。当一个关系只包含**原子值**这一约束时，称为 **1NF**。原子值即为二维表的每一行和列的交叉位置上总是精确地存在一个值，而不是值集，也就是不能“表中有表”。
- 满足“原子值”这一约束条件的关系称为**规范化关系**，简称**范式**。在关系数据库中，都是规范化的关系。

| 关系 $S$ | $S\#$ | $SN$ | $SA$ | $SD$ |
| :--- | :--- | :--- | :--- | :--- |
| 元组 1 | s80601 | 李勇 | 20 | CS |
| 元组 2 | s80201 | 刘晨 | 19 | IS |
| 元组 3 | s80305 | 王敏 | 18 | MA |
| 元组 4 | s80202 | 张立 | 19 | IS |

范式理论的发展过程：
- 1971–1972 年：CODD 系统提出 1NF、2NF、3NF 的概念，讨论了进一步规范化的问题；
- 1974 年：CODD 和 BOYCE 提出 BCNF；
- 1976 年：FAGIN 提出 4NF，后来又提出了“投影-连接范式” PJNF，也称 5NF。

各级范式间的联系：

$$\text{1NF} \supset \text{2NF} \supset \text{3NF} \supset \text{BCNF} \supset \text{4NF} \supset \text{5NF}$$

一个低一级范式的关系模式，通过**模式分解**可以转换为若干个高级范式的关系模式的集合，这一过程称作**规范化**。

### 4.2 第二范式（2NF）

- 定义：若 $R \in \text{1NF}$，且每个**非主属性完全依赖于码**，则称 $R \in \text{2NF}$。
- 注意：
  - 如果关系 $R$ 的全体属性都是 $R$ 的主属性，那么 $R \in \text{2NF}$；
  - 在 2NF 中，允许主属性部分函数依赖于码；
  - 从 1NF 中消除非主属性对码的部分函数依赖，则可获得 2NF 关系。

#### 2NF 的规范化示例
例：关系 $\text{UN}(\underline{S\#, CN}, G, SDN, MN) \in \text{1NF}$，其属性之间的函数依赖关系用**函数依赖图**表示如下，因存在 $(S\#, CN) \xrightarrow{p} SDN$ 和 $(S\#, CN) \xrightarrow{p} MN$，所以 $\text{UN} \notin \text{2NF}$。

![UN的函数依赖图（2NF分析）](image-9.webp)

采取**投影分解**方法，消除 $\text{UN}$ 中的非主属性对码的部分函数依赖：

$$\text{UN} \longrightarrow \begin{cases} \text{SG} = \text{UN}[\underline{S\#, CN}, G] \in \text{2NF} \\ \text{SDM} = \text{UN}[\underline{S\#\relax}, SDN, MN] \in \text{2NF} \end{cases}$$

![UN投影分解为SG和SDM（2NF规范化）](image-10.webp)

2NF 存在的弊病（以 $\text{SDM}$ 为例）：
- **插入异常**：有所改善，但还是存在——如果系中没有学生，则有关该系的信息就无法插入。
- **删除异常**：如果删除学生的信息，所在系的信息也随之删除了。
- **数据冗余**：得到一定改善，但每个学生都存储了所在系的系主任的信息。

### 4.3 第三范式（3NF）

- 定义：关系模式 $R\langle U, F \rangle$ 中，若不存在这样的码 $X$、属性组 $Y$ 及非主属性 $Z$（$Z \nsubseteq Y$），使得下式成立：
  $$X \to Y, \quad Y \to Z, \quad Y \nrightarrow X$$
  则称 $R \in \text{3NF}$。
  > 和传递依赖定义的区别是没有 $Y \nsubseteq X$ 这一要求。可以发现，当 $Y \subseteq X$ 时，变成不存在 $Z$ 部分依赖于 $X$，也就是第二范式的要求，所以第三范式是在第二范式基础上加要求，故有下面的定义。
- 或定义为：若关系模式 $R \in \text{2NF}$，且每个非主属性都不传递依赖于 $R$ 的任何码，则 $R \in \text{3NF}$。

#### 3NF 规范化示例
承接上述分解，检查 $\text{SG}$ 与 $\text{SDM}$：$\text{SG} \in \text{3NF}$，而 $\text{SDM}$ 中存在传递依赖 $S\# \xrightarrow{t} MN$（$S\# \to SDN, \, SDN \to MN, \, SDN \nrightarrow S\#$），故 $\text{SDM} \notin \text{3NF}$。

![SG与SDM的3NF对比](image-11.webp)

采用投影分解的方法，将 $\text{SDM}$ 规范到 3NF：

![SDM投影分解到3NF](image-12.webp)

{% note info %}
原课件第 50 页与第 51 页中将分解出的系与系主任关系模式误写为 `SDM=SDM[SDN, MN]`（及 `SDM(SDN, MN)`），结合上下文（第 6–9 页、第 68 页）该子模式应为 `DM(SDN, MN)`。
{% endnote %}

最终分解结果：

$$\text{UN}(\underline{S\#, CN}, G, SDN, MN) \longrightarrow \begin{cases} \text{SG}(\underline{S\#, CN}, G) \in \text{3NF} \\ \text{SD}(\underline{S\#\relax}, SDN) \in \text{3NF} \\ \text{DM}(\underline{SDN}, MN) \in \text{3NF} \end{cases}$$

$\text{SG}$、$\text{SD}$、$\text{DM}$ 均是单个关系表示单个实体或联系，所以所有的“异常”、“毛病”都消失了。

### 4.4 鲍伊斯-科德范式（BCNF）

#### 1. 3NF 的不完善
3NF **没有限制主属性**对码的部分与传递函数依赖。如果发生这些依赖，仍可能存在插入异常、删除异常、修改异常。

例：$\text{STC}(S, T, C)$，其中 $S$ 表示学生，$T$ 表示教师，$C$ 表示课程。每位老师只教授一门课，每门课由若干教师教，某一学生选定某门课就确定了一个固定的教师，因此具有以下函数依赖：

$$T \to C, \quad (S, C) \to T$$

$(S, T)$ 和 $(S, C)$ 为候选码。由于所有属性都是主属性，不存在非主属性，因此 $\text{STC} \in \text{3NF}$。但 $\text{STC}$ 中仍存在以下弊病：
- **插入异常**：如果没有学生选修某位老师的任课，则该老师担任课程的信息就无法插入。
- **删除异常**：删除学生选课信息，会删除掉老师的任课信息。
- **数据冗余**：每位学生都存储了有关老师所教授的课程的信息。
- **更新异常**：如果老师所教授的课程有所改动，则所有选修该老师课程的学生元组都要做改动。

#### 2. BCNF 的定义与性质
- 定义：若关系模式 $R\langle U, F \rangle \in \text{1NF}$，如果对于 $R$ 的每个函数依赖 $X \to Y$，且 $Y \nsubseteq X$ 时，$X$ 必含有码，则 $R\langle U, F \rangle \in \text{BCNF}$。
- BCNF 的三个性质：由 BCNF 的定义可以看到，每个 BCNF 的关系模式都具有如下三个性质：
  1. 所有非主属性都完全函数依赖于每个候选码；
  2. 所有主属性都完全函数依赖于每个不包含它的候选码；
  3. 没有任何属性完全函数依赖于非码的任何一组属性。

#### 3. BCNF 的规范化
对 $\text{STC}(S, T, C)$（$F = \{T \to C, \, (S, C) \to T\}$），因为 $T \to C$ 而 $T$ 不是码，所以 $\text{STC} \notin \text{BCNF}$。将其分解为：

$$\text{TC}(\underline{T}, C) \in \text{BCNF}, \quad \text{ST}(\underline{S, T}) \in \text{BCNF}$$

### 4.5 多值依赖与第四范式（4NF）

属性之间的函数依赖反映了现实世界实体一些特性之间的相互约束，此外还有其他类型的约束：多值依赖（Multivalue Dependency）、连接依赖（Join Dependency）、分层依赖（Hierarchical Dependency）、相互依赖（Mutual Dependency）。

#### 1. 多值依赖的定义
- 定义：设 $R(U)$ 是属性集 $U$ 上的一个关系模式，$X, Y, Z$ 是 $U$ 的子集，并且 $Z = U - X - Y$。关系模式 $R(U)$ 中多值依赖 $X \to\to Y$ 成立，当且仅当对 $R(U)$ 的任一关系 $r$，给定的一对 $(x, z)$ 值有**一组 $Y$ 的值**，**这组值仅仅决定于 $x$ 值而与 $z$ 值无关**。
- 形式化定义：在 $R(U)$ 的任一关系 $r$ 中，如果存在元组 $t, s$ 使得 $t[X] = s[X]$，那么就必然存在元组 $w, v \in r$（$w, v$ 可以与 $s, t$ 相同），使得：
  $$\begin{cases} w[X] = s[X] = v[X] = t[X] \\ w[Y] = t[Y], \quad v[Y] = s[Y] \\ w[Z] = s[Z], \quad v[Z] = t[Z] \end{cases}$$
  则称 $Y$ 多值依赖于 $X$，记作 $X \to\to Y$。

#### 2. 多值依赖与函数依赖的比较（有效性范围）
- $X \to Y$ 的有效性仅决定于 $X, Y$ 属性集上的值，它在任何属性集 $W$（$XY \subseteq W \subseteq U$）上都成立；
- $X \to\to Y$ 在 $U$ 上成立，则 $X \to\to Y$ 在属性集 $W$（$XY \subseteq W \subseteq U$）上成立；但 $X \to\to Y$ 在属性集 $W$（$XY \subseteq W \subseteq U$）上成立，在 $U$ 上不一定成立；
- 若 $X \to Y$ 在 $R(U)$ 上成立，则对于任何 $Y' \subseteq Y$，均有 $X \to Y'$ 成立；
- 若 $X \to\to Y$ 在 $R(U)$ 上成立，$Y' \subseteq Y$，则不一定有 $X \to\to Y'$ 成立。

#### 3. 示例：$\text{TEACH}(C, T, B)$
例：关系模式 $\text{TEACH}(C, T, B)$，$C, T, B$ 分别表示课程、教师和参考书。一门课程由多个教师担任，每个教师可以讲授多门课程；一门课程使用相同的一套参考书，每种参考书可被多门课程使用。它的码是 $(C, T, B)$，所以属于 BCNF。

| 非规范化语义表示 | $C$ | $T$ | $B$ | 1NF 关系表 | $C$ | $T$ | $B$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 物理组 | 物理 | $\{张明, 张平\}$ | $\{普通物理学, 光学原理\}$ | 物理 1 | 物理 | 张明 | 普通物理学 |
| — | — | — | — | 物理 2 | 物理 | 张明 | 光学原理 |
| — | — | — | — | 物理 3 | 物理 | 张平 | 普通物理学 |
| — | — | — | — | 物理 4 | 物理 | 张平 | 光学原理 |
| 化学组 | 化学 | $\{李勇, 王微\}$ | $\{无机化学, 有机化学\}$ | 化学 1 | 化学 | 李勇 | 无机化学 |
| — | — | — | — | 化学 2 | 化学 | 李勇 | 有机化学 |
| — | — | — | — | 化学 3 | 化学 | 王微 | 无机化学 |
| — | — | — | — | 化学 4 | 化学 | 王微 | 有机化学 |

可见，$T$ 多值依赖于 $C$，记作 $C \to\to T$；同样有 $C \to\to B$。

#### 4. 多值依赖的性质
1. **对称性**：若 $X \to\to Y$，则 $X \to\to Z$，其中 $Z = U - X - Y$。
2. 若 $X \to Y$，则 $X \to\to Y$。即函数依赖可以看作多值依赖的特殊情况。
3. 平凡与非平凡的多值依赖：若 $X \to\to Y$，而 $Z = \emptyset$（或 $Y \subseteq X$），则称 $X \to\to Y$ 为**平凡的多值依赖**；否则，当 $Z \neq \emptyset$ 且 $Y \nsubseteq X$ 时，称 $X \to\to Y$ 为**非平凡的多值依赖**。
4. 若 $X \to\to Y$，$X \to\to Z$，则 $X \to\to YZ$。
5. 若 $X \to\to Y$，$X \to\to Z$，则 $X \to\to Y \cap Z$。
6. 若 $X \to\to Y$，$X \to\to Z$，则 $X \to\to Y - Z$，$X \to\to Z - Y$。

{% note danger %}
**课件勘误**：原课件中对于平凡和非平凡多值依赖定义不严谨，少了 $Y \subseteq X$ 和 $Y \nsubseteq X$ 的条件。
{% endnote %}

#### 5. 4NF 的定义与规范化
- 定义：关系模式 $R\langle U, F \rangle \in \text{1NF}$，如果对于 $R$ 的每个非平凡的多值依赖 $X \to\to Y$（$Y \nsubseteq X$），$X$ 都含有码，则称 $R \in \text{4NF}$。
  （**4NF 所允许的非平凡多值依赖实际上是左部含有码的函数依赖**，即限制关系模式属性之间不允许有非平凡且非函数依赖的多值依赖。）
- 等价定义：关系模式 $R \in \text{BCNF}$，且不存在非平凡的非函数依赖的多值依赖，则 $R \in \text{4NF}$。
- 4NF 的规范化：非 4NF 的关系存在的弊病是数据冗余太大。
  - 例：$\text{TEACH}(C, T, B)$ 中由于 $C \to\to T, \, C \to\to B$，码为 $(C, T, B)$，所以 $\text{TEACH} \notin \text{4NF}$。如果一门课有 $m$ 个教师、$n$ 本参考书，则同一门课将有 $m \times n$ 个元组。
  - 采用模式分解消去非平凡且非函数依赖的多值依赖：将 $\text{TEACH}$ 分解为 $\text{CT}(C, T)$ 和 $\text{CB}(C, B)$，则 $\text{CT} \in \text{4NF}$、$\text{CB} \in \text{4NF}$，同一门课的元组数降为 $m + n$ 个。

### 4.6 规范化目的、过程与范式间关系

#### 1. 规范化目的与基本思想
- 在关系数据库中，对关系的最基本要求是满足第一范式。这些关系常有一些异常或冗余等弊病，规范化的目的就是要消除这些弊病。
- 规范化的基本思想是逐步消除数据依赖中不合适的部分，使数据库模式中各关系模式达到某种程度的“**分离**”，**使一个关系只描述一个实体或者实体间的一种联系**，即“**一事一地**”的设计原则。**规范化的实质是概念的单一化**。

#### 2. 规范化的过程
![关系规范化的演进过程](image-13.webp)

#### ~~3. 范式之间的关系证明~~
- $3\text{NF} \subset 2\text{NF}$：
  - 反证：设 $R \in \text{3NF}$，但 $R \notin \text{2NF}$。则按 2NF 定义，一定有非主属性部分依赖于码。设 $X$ 为 $R$ 的码，则存在 $X$ 的真子集 $X'$，以及非主属性 $Z$（$Z \nsubseteq X'$），使得 $X' \to Z$。于是在 $R$ 中存在码 $X$、属性组 $X'$ 以及非主属性 $Z$（$Z \nsubseteq X'$），使得 $X \to X'$、$X' \to Z$、$X' \nrightarrow X$ 成立，这与 $R \in \text{3NF}$ 矛盾。所以 $R \in \text{2NF}$。
- $\text{BCNF} \subset 3\text{NF}$：
  - 反证：设 $R \in \text{BCNF}$，但 $R \notin \text{3NF}$。则按 3NF 定义，一定有非主属性对码的传递函数依赖，于是存在 $R$ 的码 $X$、属性组 $Y$ 以及非主属性 $Z$（$Z \nsubseteq Y$），使得 $X \to Y$、$Y \to Z$、$Y \nrightarrow X$ 成立。由 $Y \to Z$，按 BCNF 定义，$Y$ 含有码，于是 $Y \to X$ 成立，这与 $Y \nrightarrow X$ 矛盾。所以 $R \in \text{3NF}$。
- $\text{4NF} \subset \text{BCNF}$：由 4NF 的等价定义直接可得。

---

## 五、模式分解理论

### 5.1 模式分解的定义

- 函数依赖的投影：函数依赖集合 $F_i = \{X \to Y \mid X \to Y \in F^+ \land XY \subseteq U_i\}$，称 **$F_i$ 为 $F$ 在 $U_i$ 上的投影**。
- 关系模式分解：关系模式 $R\langle U, F \rangle$ 的一个**分解 $\rho$** 是指：
  $$\rho = \{R_1\langle U_1, F_1 \rangle, \, R_2\langle U_2, F_2 \rangle, \, \dots, \, R_n\langle U_n, F_n \rangle\}$$
  其中 $U = \bigcup_{i=1}^n U_i$，并且没有 $U_i \subseteq U_j$（$1 \le i \neq j \le n$），$F_i$ 是 $F$ 在 $U_i$ 上的投影。

例：$\text{UN}(S\#, CN, G, SDN, MN)$ 的一个分解：

$$
\begin{aligned}
\rho = \{ &\text{SG}\langle (S\#, CN, G), \{(S\#, CN) \to G\} \rangle, \\
&\text{SD}\langle (S\#, SDN), \{S\# \to SDN\} \rangle, \\
&\text{DM}\langle (SDN, MN), \{SDN \to MN\} \rangle \}
\end{aligned}
$$

{% note info %}
原课件第 68 页此处也将 `DM` 写作 `SDM<(SDN, MN), {SDN -> MN}>`，阅读时注意与前文 `DM` 保持对应。
{% endnote %}

### 5.2 分解的无损连接性

#### 1. 定义
设 $\rho = \{R_1\langle U_1, F_1 \rangle, \, R_2\langle U_2, F_2 \rangle, \, \dots, \, R_k\langle U_k, F_k \rangle\}$ 是 $R\langle U, F \rangle$ 的一个分解，$r$ 是 $R\langle U, F \rangle$ 的一个关系，定义：

$$m_\rho(r) = \mathop{\bowtie}\limits_{i=1}^k \Pi_{R_i}(r)$$

其中 $\Pi_{R_i}(r) = \{t[U_i] \mid t \in r\}$，即 **$m_\rho(r)$ 是 $r$ 在 $\rho$ 中各关系模式投影上的连接**。若对于 $R\langle U, F \rangle$ 的**任何一个关系 $r$，都有 $r = m_\rho(r)$**，则称分解 **$\rho$ 具有无损连接性**，简称 **$\rho$ 为无损分解**。

#### 2. 无损分解的判定算法（Chase 表格算法）
设 $\rho = \{R_1\langle U_1, F_1 \rangle, \, \dots, \, R_k\langle U_k, F_k \rangle\}$，$U = \{A_1, A_2, \dots, A_n\}$，$F = \{\text{FD}_1, \text{FD}_2, \dots, \text{FD}_p\}$（$\text{FD}_i$ 为 $X_i \to A_i, \, X_i \subseteq U$）：

1. 建立 $n$ 列 $k$ 行的表 TB：
   - 每一列对应一个属性 $A_j$；
   - 每一行对应分解中的一个关系模式 $R_i$；
   - 分量的取值：
     $$C_{ij} = \begin{cases} a_j, & A_j \in U_i \\ b_{ij}, & A_j \notin U_i \end{cases}$$
2. 对 $F$ 中每一个函数依赖 $X \to Y$：若 TB 中存在元组 $t_1, t_2$，使得 $t_1[X] = t_2[X]$，则对每一个 $A_j \in Y$：
   - ① 若 $t_1[A_j], t_2[A_j]$ 中有一个等于 $a_j$，则另一个也改为 $a_j$；
   - ② 若 ① 不成立，则令 $t_1[A_j]$ 与 $t_2[A_j]$ 相等（若 $t_1$ 的行号小于 $t_2$，通常将 $t_2[A_j]$ 改为 $t_1[A_j]$，即统一改为较小行号的 $b$ 值）。
3. 反复执行（2），直至：
   - ① TB 中出现一行为 $a_1, a_2, \dots, a_n$ 的一行；
   - ② TB 不再发生变化，且没有一行为 $a_1, \dots, a_n$。
   在 ① 情况下，$\rho$ 为无损分解，否则为有损分解。

{% note info %}
原课件第 71 页步骤（2）将“$F$”误写为“$\text{FD}_i$”、列下标误用为 $i$（与步骤（1）中的 $C_{ij}$、$a_j$ 冲突），且规则 ② 原文为“取 $t_1[A_i] = t_2[A_i]$（$t_1$ 的行号小于 $t_2$）”。此处的“$=$”是数学上的“令二者相等”（即保留较小行号 $t_1$ 的 $b$ 符号，把 $t_2[A_j]$ 改为 $t_1[A_j]$），并非编程中的“把右值赋给左值”；实际上只要统一成同一个 $b$ 符号（取较小或较大行号在算法上均等价）。
{% endnote %}

例：$U = \{A, B, C, D, E\}$，$F = \{AB \to C, \, C \to D, \, D \to E\}$，$\rho = \{(A, B, C), \, (C, D), \, (D, E)\}$。

![无损分解Chase表格判定示例](image-14.webp)

因第 1 行最终变为全 $a$ 行 $(a_1, a_2, a_3, a_4, a_5)$，故 $\rho$ 为无损分解。

#### 3. 二元分解无损连接判定准则
- **定理**：$R\langle U, F \rangle$ 的一个分解 $\rho = \{R_1\langle U_1, F_1 \rangle, \, R_2\langle U_2, F_2 \rangle\}$ 具有无损连接性的充分必要条件是：
  $$U_1 \cap U_2 \to U_1 - U_2 \in F^+ \quad \text{或} \quad U_1 \cap U_2 \to U_2 - U_1 \in F^+$$
  即 **$R_1, R_2$ 的共同属性至少构成 $R_1, R_2$ 二者之一的候选码**。

### 5.3 分解的保持函数依赖性

- **定义**：若 $F^+ = \left(\bigcup_{i=1}^k F_i\right)^+$，则称 $R\langle U, F \rangle$ 的分解 $\rho = \{R_1\langle U_1, F_1 \rangle, \, \dots, \, R_k\langle U_k, F_k \rangle\}$ 保持函数依赖。
- **保持函数依赖性的判定方法**：
  设 $G = \bigcup_{i=1}^k F_i$，则 $F^+ = G^+ \iff F \subseteq G^+$ 且 $G \subseteq F^+$（而 $G \subseteq F^+$ 恒成立）。要判定 $F \subseteq G^+$，只需逐一对 $F$ 中函数依赖 $X \to Y$，考察 $Y$ 是否属于 $X_G^+$。若有 $F$ 中的函数依赖不满足该条件，则 $F^+ \neq G^+$，$\rho$ 未保持函数依赖。（含义：**$R$ 中的每个函数依赖都能够从 $R_1, \dots, R_k$ 函数依赖的并集中逻辑导出**。）

例：$R = \langle ABC, \{A \to B, \, B \to C\} \rangle$，$\rho = \{\langle AB, \{A \to B\} \rangle, \, \langle AC, \{A \to C\} \rangle\}$。
- 则 $G = \{A \to B, \, A \to C\}$，$G^+ = \{A \to B, \, A \to C, \, A \to BC\}$；
- $B$ 关于 $G$ 的闭包 $B_G^+ = \{B\}$，因为对于 $F$ 中 $B \to C$，$C \notin B_G^+$，所以 $F \nsubseteq G^+$，$F^+ \neq G^+$，$\rho$ 未保持函数依赖；
- 而用二元判定定理检查公共属性 $A$：$A \to B \in F^+$（且 $A \to C \in F^+$），故 $\rho$ 是无损分解。

### 5.4 模式分解的原则与能达到的范式等级

#### 1. 模式分解的原则
规范化通过投影分解来完成，**投影分解不是唯一的，并且结果大不相同**。例如，对于 $\text{SDM}(S\#, SDN, MN)$ 到 3NF 的投影分解：

| 分解方案 | 子关系模式 | 无损连接性 | 保持函数依赖 |
| :--- | :--- | :--- | :--- |
| （1） | $\text{SD}(S\#, SDN)$、$\text{SM}(S\#, MN)$ | 具有无损连接性 | 未保持函数依赖 |
| （2） | $\text{SM}(S\#, MN)$、$\text{DM}(SDN, MN)$ | 不具有无损连接性 | 未保持函数依赖 |
| （3） | $\text{SD}(S\#, SDN)$、$\text{DM}(SDN, MN)$ | 具有无损连接性 | 保持函数依赖 |

![SDM属性函数依赖关系图](image-15.webp)

因此，**投影分解中应遵循的原则**是：
1. **具有无损连接性**；
2. **保持函数依赖**。

#### 2. 模式分解能够达到的范式等级
- 若要求**分解保持函数依赖**，那么模式分解**总可以达到 3NF，但不一定能达到 BCNF**；
- 若要求**分解具有无损连接性，那一定可以达到 4NF 或更高**；
- 若要求**分解既保持函数依赖，又具有无损连接性，可以达到 3NF，但不一定能达到 BCNF**。

### 5.5 关系模式的分解算法

#### 1. 达到 3NF 且保持函数依赖的分解算法
- 输入：关系模式 $R\langle U, F \rangle$
- 输出：保持函数依赖且每个子模式均属于 $\text{3NF}$ 的分解 $\rho$
- 算法步骤：
  1. **对 $F$ 进行极小化处理**，仍记为 $F$；
  2. 找出不在 $F$ 中出现的属性，将它们构成一个关系模式，并从 $U$ 中去掉它们（剩余属性仍记为 $U$）；
  3. 若有 $X \to A \in F$，且 $XA = U$，则 $\rho = \{R\}$，算法终止；
  4. 对 **$F$ 按具有相同左部的原则进行分组**（设为 $k$ 组），**每一组函数依赖所涉及的属性全体为 $U_i$**，若有 $U_i \subseteq U_j$（$i \neq j$），则去掉 $U_i$。令 $F_i$ 为 $F$ 在 $U_i$ 上的投影，则 **$\rho = \{R_1\langle U_1, F_1 \rangle, \, \dots, \, R_k\langle U_k, F_k \rangle\}$ 是 $R\langle U, F \rangle$ 的一个保持函数依赖的分解**，并且每个 **$R_i\langle U_i, F_i \rangle \in \text{3NF}$**。

- 示例 1：$U = \{S\#, SDN, MN, C\#, G\}$，$F = \{S\# \to SDN, \, S\# \to MN, \, SDN \to MN, \, (S\#, C\#) \to G\}$。
  1. $F_m = \{S\# \to SDN, \, SDN \to MN, \, (S\#, C\#) \to G\}$；
  2. 保持函数依赖的分解：
     $$\rho = \{ \langle (S\#, SDN), \, S\# \to SDN \rangle, \; \langle (SDN, MN), \, SDN \to MN \rangle, \; \langle (S\#, C\#, G), \, (S\#, C\#) \to G \rangle \}$$
  该分解同时具有无损连接性。
- 示例 2：$R(ABC; \, A \to C, \, B \to C)$。
  - 保持函数依赖分解：$\rho = \{\langle AC; \, A \to C \rangle, \, \langle BC; \, B \to C \rangle\}$。
  - 注：公共属性为 $C$，而 $C \nrightarrow A$ 且 $C \nrightarrow B$，故该分解是有损的。

#### 2. 达到 3NF 且同时保持无损连接与函数依赖的分解算法
- 输入：关系模式 $R\langle U, F \rangle$
- 输出：既保持无损连接又保持函数依赖的 $\text{3NF}$ 分解 $\tau$
- 算法步骤：设 $\rho = \{R_1\langle U_1, F_1 \rangle, \, \dots, \, R_k\langle U_k, F_k \rangle\}$ 是 $R\langle U, F \rangle$ 的一个保持函数依赖的 $\text{3NF}$ 分解。设 **$X$ 为 $R\langle U, F \rangle$ 的码**：
  1. **若有某个 $U_i$，满足 $X \subseteq U_i$**，则 $\rho$ 即为所求；
  2. 否则**令 $\tau = \rho \cup \{R^*\langle X, F_X \rangle\}$，$\tau$ 即为所求**。

{% note success %}
若 $R\langle U, F \rangle$ 存在多个候选码：先检查 $\rho$ 中是否已有某个 $U_i$ 包含任一候选码；若均不包含，任选一个（通常取属性数最少或指定为主码的）候选码 $X$ 构造 $R^*\langle X, F_X \rangle$ 加入即可。
{% endnote %}

- 示例 1：求 $R(ABC; \, A \to C, \, B \to C)$ 的保持无损连接和函数依赖的 3NF 分解。
  1. 按保持函数依赖分解进行分组，$\rho = \{\langle AC; \, A \to C \rangle, \, \langle BC; \, B \to C \rangle\}$；
  2. 码为 $AB$，各子模式均不含 $AB$，故 $\tau = \rho \cup \{AB\}$；
  3. 最后的分解为：$\{\langle AC; \, A \to C \rangle, \, \langle BC; \, B \to C \rangle, \, \{AB\}\}$。

#### 3. 达到 BCNF 无损连接分解算法
- 输入：给定关系模式 $R\langle U, F \rangle$
- 输出：每个子模式均属于 $\text{BCNF}$ 的无损连接分解 $\rho$
- 算法步骤：
  1. 令 $\rho = \{R\langle U, F \rangle\}$；
  2. 检查 $\rho$ 中各关系模式是否属于 $\text{BCNF}$，若是，则算法终止；
  3. 设 $\rho$ 中 $R_i\langle U_i, F_i \rangle$ 不属于 $\text{BCNF}$，则存在函数依赖 **$X \to A$** $\in F_i^+$（$A \notin X$），**且 $X$ 不是 $R_i$ 的码**，则 $XA$ 是 $U_i$ 的真子集，将 **$R_i$ 分解为 $\sigma = \{S_1, S_2\}$**，其中：
     $$U_{S_1} = XA, \quad U_{S_2} = U_i - \{A\}$$
     以 $\sigma$ 代替 $R_i$，返回到（2）。

- 示例 1：有 $R\langle U, F \rangle$，其中 $U = \{S\#, SD, MN, C\#, G\}$，$F = \{S\# \to SD, \, S\# \to MN, \, SD \to MN, \, (S\#, C\#) \to G\}$，将 $R$ 无损分解到 BCNF。
  1. 先对 $SD \to MN$ 分解：$U_1 = \{S\#, SD\}, \, F_1 = \{S\# \to SD\}$（原课件此步按 $S\# \to SD$ 与其余分离得到），$U_2 = \{S\#, MN, C\#, G\}, \, F_2 = \{S\# \to MN, \, (S\#, C\#) \to G\}$；
  2. 对 $U_2$ 中 $S\# \to MN$ 继续分解：$U_1 = \{S\#, SD\}, \, F_1 = \{S\# \to SD\}$，$U_2 = \{S\#, MN\}, \, F_2 = \{S\# \to MN\}$，$U_3 = \{S\#, C\#, G\}, \, F_3 = \{(S\#, C\#) \to G\}$；
  3. 最终 $\rho = \{R_1\langle U_1, F_1 \rangle, \, R_2\langle U_2, F_2 \rangle, \, R_3\langle U_3, F_3 \rangle\}$，且 $R_1, R_2, R_3$ 均属于 BCNF。

---

## 六、候选码的求解理论和算法

### 6.1 属性四分类与快速求解候选码的充分条件

对于关系 $R\langle U, F \rangle$，其属性可分为 4 类：
- **L** 类：仅出现在 $F$ 的函数依赖**左部**的属性。
- **R** 类：仅出现在 $F$ 的函数依赖**右部**的属性。
- **N** 类：在 $F$ 的函数依赖左右两边**均未出现**的属性。
- **LR** 类：在 $F$ 的函数依赖左右两边**均出现**的属性。

例：$R(ABC; \, A \to C, \, B \to C)$ 中，$A, B$ 为 L 类属性，$C$ 为 R 类属性，故 $(A, B)$ 为唯一候选码。

#### 快速求解候选码的定理与推论
- **定理 1**：对于关系 $R\langle U, F \rangle$，若 $X$（$X \subseteq U$）是 **L 类属性**，则 $X$ 必为 $R$ 的任一候选码成员。
  - **推论 1.1**：对于关系 $R\langle U, F \rangle$，若 **$X$（$X \subseteq U$）是 L 类属性，且 $X_F^+ = U$，则 $X$ 必为 $R$ 的唯一候选码**。
- **定理 2**：对于关系 $R\langle U, F \rangle$，若 $X$（$X \subseteq U$）是 **R 类属性**，则 $X$ 不在 $R$ 的任何候选码中。
- **定理 3**：对于关系 $R\langle U, F \rangle$，若 $X$（$X \subseteq U$）是 **N 类属性**，则 **$X$ 必包含在 $R$ 的任一候选码中**。
  - **推论 3.1**：对于关系 $R\langle U, F \rangle$，若 **$X$（$X \subseteq U$）是 N 类和 L 类组成的属性集，且 $X_F^+ = U$**，则 **$X$ 为 $R$ 的唯一候选码**。

#### 候选码求解示例
- 例 1：设有关系模式 $R(A, B, C, D)$，其函数依赖集 $F = \{D \to B, \, B \to D, \, AD \to B, \, AC \to D\}$，求 $R$ 的所有候选码。
- 例 2：设有关系模式 $R(A, B, C, D, E, P)$，其函数依赖集 $F = \{A \to D, \, E \to D, \, D \to B, \, BC \to D, \, DC \to A\}$，求 $R$ 的所有候选码。

{% note success %}
例题解析提示：
- 例 1：L 类属性为 $\{A, C\}$，LR 类为 $\{B, D\}$，无 R/N 类。计算 $(AC)_F^+$：由 $AC \to D$、$D \to B$ 得 $(AC)_F^+ = ABCD = U$，故 $AC$ 为唯一候选码。
- 例 2：L 类属性为 $\{C, E\}$，N 类属性为 $\{P\}$，LR 类为 $\{A, B, D\}$，无 R 类。令 $X = L \cup N = \{C, E, P\}$，$(CEP)_F^+ = CEPD B A = U$（因 $E \to D, D \to B$，$BC \to D$，$DC \to A$），故 $CEP$ 为唯一候选码。
{% endnote %}

### 6.2 左边为单属性的函数依赖集候选码成员的图论判定方法

- 定义 1（函数依赖关系图）：函数依赖关系图 $G$ 是一个有序二元组 $(U, F)$，记作 $G = (U, F)$，其中：
  1. $U = (A_1, A_2, \dots, A_n)$ 是有限非空集，$A_i$（$i = 1, 2, \dots, n$）是 $G$ 的结点，它们表示对应关系模式 $R(A_1, A_2, \dots, A_n)$ 的属性。
  2. $F$ 是 $G$ 的边集，其元素是 $G$ 的一条有向边，每条边 $(A_i, A_j)$ 表示一个函数依赖 $A_i \to A_j$，则 $F$ 是 $R$ 的单属性最小依赖集。
- 定义 2（图论术语）：在一个函数依赖图中有如下术语：
  - **原始点**：只有引出线而无引入线的结点，表示 L 类属性；
  - 终结点：只有引入线而无引出线的结点，表示 R 类属性；
  - 途中点：既有引出线又有引入线的结点，表示 LR 类属性；
  - **孤立点**：既无引出线又无引入线的结点，表示 N 类属性；
  - **关键点：原始点和孤立点统称为关键点**；
  - 关键属性：关键点对应的属性；
  - **独立回路：不能由其他结点到达的回路**。（回路：有向图 $G = (V, E)$ 中，若边序列 $P = (e_{i1}, e_{i2}, \dots, e_{iq})$，如果 $e_{iq}$ 的终点也是 $e_{i1}$ 的始点，则称 $P$ 是 $G$ 的一条有向回路。）

#### 核心图论定理
- **定理 4**：关系模式 $R$ 的函数依赖图 $G$ 中若存在关键点，则**关键点对应的属性必在 $R$ 的任何候选码中**，而所有终结点必不在 $R$ 的任何候选码中。
- **定理 5**：关键属性集 $X$ 是 $R$ 的唯一候选码的充要条件是 $X$ 能到达 $G$ 中的任一结点。
  - **推论 5.1**：在单属性情况下，**$R$ 具有唯一候选码的充要条件是 $G$ 中不存在独立的回路**。
  
  {% note danger %}
**课件勘误**：原课件漏了关键二字。
  {% endnote %}

- **定理 6**：设 $Y$ 是途中点，则 $Y$ 必在某个候选码中的充要条件是 $Y$ 为某一独立回路中的结点。
- **定理 7**：设 $F$ 是单属性依赖集，$X$ 是 $R$ 的关键属性集，$G$ 中存在 $k$（$k \ge 1$）个独立回路 $r_1, r_2, \dots, r_k$，则：
  1. $R$ 的候选码必不唯一；
  2. **$R$ 的候选码均由两部分构成**：
     - **关键属性集 $X$（$X$ 可为空）**；
     - **$k$ 个独立回路结点集的笛卡儿积的任一元素**；
  3. 候选码的个数等于 $k$ 个独立回路中结点个数的乘积（$|r_1| \times |r_2| \times \dots \times |r_k|$）；
  4. 每个候选码所含属性个数是一个常数，等于关键属性个数加上独立回路个数 $k$（$|X| + k$）。

#### 算法 1：单属性依赖集候选码图论求解法
- 输入：关系模式 $R$，$R$ 的单属性函数依赖集 $F$
- 输出：$R$ 的所有候选码
- 算法：
  1. **求 $F$ 的最小依赖集 $F_m$**；
  2. 构造函数依赖图 $G$；
  3. **从 $G$ 中找出关键属性集 $X$**（$X$ 可为空）；
  4. **查看 $G$ 中有无独立回路**，若无则输出 $X$ 即为 $R$ 的唯一候选码，结束；若有则继续（5）；
  5. 从**各独立回路中各取一结点对应的属性与 $X$ 组成一个候选码**，并重复这一过程，**直至取尽所有可能组合**，即为 $R$ 的全部候选码，结束。

例：设 $R(O, B, I, S, Q, D)$，$F = \{S \to D, \, D \to S, \, I \to B, \, B \to I, \, B \to O, \, O \to B\}$，求 $R$ 的所有候选码。

![单属性依赖集有向图及独立回路示例](image-16.webp)

解：
- $F_m = F$；
- 构造函数依赖图（如上图所示）；
- 关键属性集 $\{Q\}$；
- 图中有四条回路（$S \leftrightarrow D$、$I \leftrightarrow B$、$B \leftrightarrow O$ 以及 $I \to B \to O \to B \to I$），其中两条独立回路为 $\{S, D\}$ 与 $\{I, B, O\}$，所以每个候选码有 $1 + 2 = 3$ 个属性，共有 $2 \times 3 = 6$ 个候选码；
- $R$ 的所有候选码为：$QSI$、$QSB$、$QSO$、$QDI$、$QDB$、$QDO$。

### 6.3 多属性依赖集候选码求解法

算法 2：多属性依赖集候选码求解法
- 输入：关系模式 $R\langle U, F \rangle$
- 输出：$R$ 的所有候选码
- 算法：
  1. 将 $R$ 的所有属性分为 $L$、$R$、$N$ 和 $LR$ 四类，并**令 $X$ 代表 $L$、$N$ 两类**，**$Y$ 代表 $LR$ 类**；
  2. **求 $X_F^+$**，**若 $X_F^+ = U$**，则 $X$ 即为 $R$ 的唯一候选码，结束；否则，继续；
  3. 对于 **$Y$ 中的任一属性 $A$，求 $(XA)_F^+$**，若 $(XA)_F^+ = U$，则 $XA$ 为一候选码；否则在 $Y$ 中依次取两个、三个、……（同时注意避开已求得候选码的超集），求其属性闭包，直到其闭包包含 $R$ 的全部属性。

---

> 上一章：[BUAA DB 第四章：数据库保护](/2026/12/04/buaa-db-ch4/) ｜ [BUAA DB 专栏导航](/db/) ｜ 下一章：[BUAA DB 第六章：数据库设计](/2026/12/06/buaa-db-ch6/)
>
> 配套资料：[BUAA_DB GitHub 仓库](https://github.com/wv-ce/BUAA_DB) ｜ [平时作业解答](https://github.com/wv-ce/BUAA_DB/tree/main/%E4%BD%9C%E4%B8%9A) ｜ [2022–2023 期末解答 PDF](https://github.com/wv-ce/BUAA_DB/blob/main/%E5%BE%80%E5%B9%B4%E9%A2%98%E8%A7%A3%E7%AD%94/2022-2023%E6%9C%9F%E6%9C%AB%E8%A7%A3%E7%AD%94.pdf)
