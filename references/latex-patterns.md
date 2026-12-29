# XeLaTeX 阅读理解讲义模板

> 若主 TeX 已定义同名宏，不要重复定义；先检索 `readpassage`、`readsolve`、`grammarlist`、`keypoint`、`loclabel`。

## 1. 排版取向

```latex
\usepackage{enumitem}
\usepackage{tcolorbox}
\tcbuselibrary{breakable,skins}
\usepackage{fvextra}

% 中文讲义使用左对齐和较宽段距，避免两端对齐拉大字间距。
\setlength{\parskip}{6pt plus 1pt}
\setlist[itemize]{leftmargin=1.5em,itemsep=4pt,topsep=4pt}
\setlist[enumerate]{leftmargin=1.8em,itemsep=4pt,topsep=4pt}
\emergencystretch=3em
\tolerance=2000

% 行内方法名不要从单词中间硬拆；代码块环境可单独允许任意断行。
\fvset{breaklines,breakanywhere=false,breakafter={ .}}
```

表格使用左对齐自动换行列：

```latex
\begin{longtable}{@{}>{\raggedright\arraybackslash}p{3.4cm}
>{\raggedright\arraybackslash}p{10.8cm}@{}}
```

## 2. 阅读前文和讲题框

```latex
\newtcolorbox{readpassage}{breakable,enhanced,colback=blue!4!white,
  colframe=blue!70!black,boxrule=0.6pt,arc=2pt,left=8pt,right=8pt,
  title={\bfseries\small 前文读懂：答案都能在这段里找到},
  before upper={\vspace{3pt}\raggedright\setlength{\parskip}{5pt plus 1pt}}}

\newtcolorbox{readsolve}{breakable,enhanced,colback=orange!4!white,
  colframe=orange!72!black,boxrule=0.6pt,arc=2pt,left=8pt,right=8pt,
  title={\bfseries\small 阅读理解式讲题：定位前文，再排除选项},
  before upper={\vspace{3pt}\raggedright\setlength{\parskip}{5pt plus 1pt}}}

\newenvironment{grammarlist}{%
  \par\smallskip\small\raggedright
  \begin{itemize}[leftmargin=1.5em,itemsep=4pt,topsep=4pt]
}{%
  \end{itemize}\par
}

\newcommand{\glabel}[1]{{\color{blue!80!black}\bfseries #1：}}
\newcommand{\loclabel}{{\color{blue!80!black}\bfseries 前文定位：}}
\newcommand{\keypoint}[1]{{\color{red!80!black}\bfseries\raggedright 必背题眼：#1\par}}
```

## 3. 单个考点顺序

```latex
\kd{题型与题号}{考点标题}{来源章节}

\begin{readpassage}
术语第一次出现时写同位语。

例如：ContentResolver，也就是客户端访问 ContentProvider 的请求代理。

一句或一个动作单独成段，避免大段密排。

\begin{grammarlist}
\item \glabel{同位语}……
\item \glabel{时间}……
\item \glabel{地点}……
\item \glabel{人物}……
\item \glabel{原因状语}……
\item \glabel{目的和定语}……
\item \glabel{起因—经过—结果}……
\end{grammarlist}

\keypoint{可直接誊写的结论、方法顺序或判断口径。}
\end{readpassage}

% 有储备库原题时：先原题，再 readsolve。
\input{parts/orig/o123}

\begin{readsolve}
第 123 题问什么。

前文哪一句对应。

正确项为什么对，错误项分别错在哪里。

最终答案：X。
\end{readsolve}

\begin{exlist}
\item 仿真题干……
\begin{choices}
\item 选项 A
\item 选项 B
\end{choices}
\begin{ans}
\textbf{答案：A}。

\loclabel 定位到题前哪一句。

B 错在……；C 错在……；D 错在……。
\end{ans}
\end{exlist}
```

## 4. 同位语写法

优先使用以下句式：

- `X，也就是……`
- `X，即……`
- `X 是一种/一个/用来……的……`
- `X（……的中文解释）`
- 方法名后说明参数、返回值、调用时机和所属组件。

示例：

```latex
\Verb|UriMatcher|，也就是在 Provider 内部匹配 URI 路径并返回自定义编号的工具类。

调用 \Verb|addURI(authority, path, code)| 注册规则；
三个参数分别是授权名、路径规则和命中后的匹配码。
```

同一考点内重复出现的术语不必每次重复定义；但跨考点、跨章节或考生可能跳读时，应再次给出简短解释。

## 5. 答案长度与错因

每个仿真答案至少包含：

1. 明确答案；
2. `前文定位`；
3. 正确项依据；
4. 错误项错因或正确说法；
5. 必要时给可誊写结论。

不要只写“略”“见前文”“A 正确”。机器审计会去掉 LaTeX 命令和空白后统计可见字符，默认阈值为 55。

## 6. 编译命令

```powershell
xelatex -interaction=nonstopmode "讲义_vX.Y.Z.tex"
xelatex -interaction=nonstopmode "讲义_vX.Y.Z.tex"
```

若上一次编译被中断且 `.aux/.toc/.out` 损坏，删除对应版本辅助文件、重新生成章节，再连续编译两遍。
