% =====================================================================
%  qlutr.cls  --  Technical-report class for
%      Qilu University of Technology (Shandong Academy of Sciences)
%      National Supercomputing Center in Jinan
%      University of Chinese Academy of Sciences
%
%  Style inspired by modern AI-lab technical reports.
%  Compile with pdflatex (or latexmk -pdf).
% =====================================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{qlutr}[2026/11/01 v1.0 QLU / NSCC-Jinan / UCAS Technical Report]

% ---------------- options ----------------
\newif\ifqlu@cover  \qlu@covertrue
\newif\ifqlu@draft  \qlu@draftfalse
\DeclareOption{nocover}{\qlu@coverfalse}
\DeclareOption{draft}{\qlu@drafttrue}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[a4paper,11pt]{article}

% ---------------- page & fonts ----------------
\RequirePackage[a4paper,left=2.4cm,right=2.4cm,top=2.55cm,bottom=2.5cm,
                headheight=22pt,headsep=10pt,footskip=28pt]{geometry}
\RequirePackage[T1]{fontenc}
\RequirePackage{amsmath,amsthm}
\RequirePackage{newtxtext}
\RequirePackage{newtxmath}
\RequirePackage[lining,scale=0.95]{sourcesanspro}
\RequirePackage[scaled=0.92]{inconsolata}
\RequirePackage[letterspace=120]{microtype}
\RequirePackage[dvipsnames]{xcolor}

% ---------------- graphics ----------------
\RequirePackage{graphicx}
\RequirePackage{qlulogos}
% Page chrome uses the bright true blue of the reference report,
% not the darker navy of the earlier draft.
\definecolor{PaperBlue}{HTML}{0A3D82}
\colorlet{QLUBlue}{PaperBlue}
\definecolor{QLUDark}{HTML}{1B4F9C}
\RequirePackage{tikz}
\usetikzlibrary{arrows.meta,positioning,fit,backgrounds,calc,shapes.geometric,
                shapes.misc,decorations.pathreplacing,shadows.blur,patterns}
\RequirePackage{pgfplots}
\pgfplotsset{compat=1.18}
\usepgfplotslibrary{groupplots,fillbetween}
\RequirePackage{adjustbox}
\RequirePackage[most]{tcolorbox}
\RequirePackage{fontawesome5}

% ---------------- tables, lists, captions ----------------
\RequirePackage{booktabs,multirow,array,tabularx,makecell}
\RequirePackage{enumitem}
\setlist{itemsep=2pt,topsep=4pt,leftmargin=1.6em}
\setlist[itemize]{label={\color{QLUBlue}\small$\blacktriangleright$}}
\RequirePackage[font=small,labelfont={bf,sf,color=QLUBlue},labelsep=period,
                skip=6pt]{caption}
\RequirePackage{subcaption}
\RequirePackage[ruled,vlined,linesnumbered]{algorithm2e}
\SetAlFnt{\small}\SetAlCapFnt{\small\sffamily\bfseries}
\SetAlCapNameFnt{\small}

% ---------------- section styles ----------------
\RequirePackage[explicit]{titlesec}
\titleformat{\section}
  {\Large\bfseries\color{PaperBlue}}{\thesection}{0.65em}{#1}
\titleformat{name=\section,numberless}
  {\Large\bfseries\color{PaperBlue}}{}{0pt}{#1}
\titleformat{\subsection}
  {\large\bfseries\color{PaperBlue}}{\thesubsection}{0.6em}{#1}
\titleformat{\subsubsection}
  {\normalsize\bfseries\color{PaperBlue!85!black}}{\thesubsubsection}{0.55em}{#1}
\titleformat{\paragraph}[runin]
  {\sffamily\normalsize\bfseries\color{QLUDark}}{}{0pt}{#1}
\titlespacing*{\section}{0pt}{2.2ex plus .6ex}{1.4ex}
\titlespacing*{\subsection}{0pt}{1.8ex plus .5ex}{0.8ex}
\titlespacing*{\paragraph}{0pt}{1.0ex plus .4ex}{0.8em}

% ---------------- links & references ----------------
\RequirePackage[numbers,sort&compress]{natbib}
\RequirePackage[hyperfootnotes=false]{hyperref}
\hypersetup{colorlinks=true,linkcolor=blue,citecolor=blue,
            urlcolor=blue,pdfborder={0 0 0}}
\RequirePackage[capitalise,nameinlink]{cleveref}
\crefname{algocf}{Algorithm}{Algorithms}
\urlstyle{tt}

% ---------------- metadata ----------------
\def\qlu@reporttype{Technical Report}
\def\qlu@shorttitle{}
\def\qlu@subtitle{}
\def\qlu@affiliations{}
\def\qlu@reportdate{\today}
\def\qlu@links{}
\newcommand{\reporttype}[1]{\def\qlu@reporttype{#1}}
\newcommand{\shorttitle}[1]{\def\qlu@shorttitle{#1}}
\newcommand{\subtitle}[1]{\def\qlu@subtitle{#1}}
\newcommand{\affiliations}[1]{\def\qlu@affiliations{#1}}
\newcommand{\reportdate}[1]{\def\qlu@reportdate{#1}}
\newcommand{\links}[1]{\def\qlu@links{#1}}
% helpers for the author block
\newcommand{\affil}[1]{\textsuperscript{\color{QLUBlue}#1}}
\newcommand{\equalcontrib}{\textsuperscript{\color{QLUBlue}$\ast$}}
\newcommand{\corresponding}{\textsuperscript{\color{PaperBlue}$\dagger$}}
\newcommand{\linkitem}[2]{\mbox{{\color{QLUBlue}#1}\hspace{0.35em}#2}\hspace{1.4em}}
\newcommand{\githublink}[1]{\linkitem{\faGithub}{\href{https://#1}{\nolinkurl{#1}}}}
\newcommand{\homepagelink}[1]{\linkitem{\faGlobe}{\href{https://#1}{\nolinkurl{#1}}}}
\newcommand{\emaillink}[1]{\linkitem{\faEnvelope[regular]}{\href{mailto:#1}{\nolinkurl{#1}}}}
\newcommand{\hflink}[1]{\mbox{%
  \raisebox{-0.2em}{\includegraphics[height=1.25em]{logos/use/hf-logo.pdf}}\hspace{0.28em}%
  \href{https://#1}{\nolinkurl{#1}}}\hspace{1.15em}}

% ---------------- header / footer ----------------
\RequirePackage{fancyhdr}
\fancypagestyle{qlu}{%
  \fancyhf{}%
  \fancyfoot[C]{\footnotesize\color{PaperBlue}\thepage}%
  \renewcommand{\headrulewidth}{0pt}%
  \renewcommand{\headrule}{}%
  \renewcommand{\footrulewidth}{0pt}}
\fancypagestyle{qlucover}{%
  \fancyhf{}\renewcommand{\headrulewidth}{0pt}\renewcommand{\headrule}{}%
  \fancyfoot[C]{\footnotesize\color{PaperBlue}\thepage}}
\pagestyle{qlu}

% ---------------- masthead: QLU seal, NSCC emblem, UCAS seal, flush left ----------------
\definecolor{MastheadBlue}{HTML}{1767DA}
\newcommand{\qlu@mastlogo}[1]{%
  \raisebox{-0.5\height}{\includegraphics[height=0.98cm]{#1}}}

% ---------------- title ----------------
\renewcommand{\maketitle}{%
  \thispagestyle{qlucover}%
  \vspace*{-1.15cm}%
  \noindent
  \qlu@mastlogo{logos/use/qlu-seal.png}\hspace{0.95em}%
  \qlu@mastlogo{logos/use/nscc-emblem.png}\hspace{0.95em}%
  \qlu@mastlogo{logos/use/ucas-seal-vector.pdf}%
  \par\vspace{0.28em}%
  {\color{MastheadBlue}\hrule height 1.1pt}\par
  \vspace{1.1em}%
  \begin{center}
    {\bfseries\fontsize{20.5}{25}\selectfont\@title\par}%
    \ifx\qlu@subtitle\@empty\else
      \vspace{0.28em}{\large\color{black!58}\qlu@subtitle\par}\fi
    \vspace{0.85em}%
    {\renewcommand{\and}{\unskip,\ }\@author\par}
    \ifx\qlu@affiliations\@empty\else
      \vspace{0.55em}{\small\color{black!75}\qlu@affiliations\par}\fi
    \vspace{0.35em}%
    {\small\color{black!55}\qlu@reportdate\par}
  \end{center}
  \vspace{0.15em}%
  \ifqlu@draft\qlu@draftmark\fi}

\newcommand{\qlu@draftmark}{%
  \begin{tikzpicture}[remember picture,overlay]
    \node[rotate=45,scale=9,opacity=.06,font=\sffamily\bfseries,text=UCASRed]
      at (current page.center) {DRAFT};
  \end{tikzpicture}}

% ---------------- abstract ----------------
\let\abstract\relax\let\endabstract\relax
\newtcolorbox{abstract}{enhanced,breakable,
  colback=PaperBlue!9,colframe=PaperBlue!9,
  boxrule=0pt,arc=10pt,left=13pt,right=13pt,top=8pt,bottom=9pt,
  fontupper=\small,
  before upper={\begin{center}\sffamily\bfseries\color{PaperBlue}Abstract\end{center}\vspace{-0.55em}},
  after upper={\ifx\qlu@links\@empty\else\par\vspace{0.45em}{\footnotesize\qlu@links\unskip}\fi}}
\newcommand{\keywords}[1]{\par\smallskip\noindent
  {\sffamily\bfseries\color{QLUBlue}Keywords:}\ #1}

% ---------------- highlight boxes ----------------
\newtcolorbox{findingbox}[1][Key Finding]{enhanced,breakable,
  colback=QLUBlue!4,colframe=QLUBlue,boxrule=0.6pt,arc=3pt,
  left=8pt,right=8pt,top=10pt,bottom=6pt,fontupper=\small,
  attach boxed title to top left={xshift=8pt,yshift=-8pt},
  boxed title style={colback=QLUBlue,colframe=QLUBlue,arc=2pt,boxrule=0pt},
  fonttitle=\sffamily\bfseries\small,coltitle=white,
  title={\faLightbulb[regular]\hspace{0.4em}#1},before skip=10pt,after skip=10pt}
\newtcolorbox{notebox}[1][Note]{enhanced,breakable,
  colback=NSCCTeal!6,colframe=NSCCTeal!6,boxrule=0pt,arc=2pt,
  borderline west={3pt}{0pt}{NSCCTeal},fontupper=\small,left=10pt,
  before upper={{\sffamily\bfseries\color{NSCCDeep}\faInfoCircle\hspace{0.4em}#1.}\ }}
\newtcolorbox{warnbox}[1][Caveat]{enhanced,breakable,
  colback=UCASRed!5,colframe=UCASRed!5,boxrule=0pt,arc=2pt,
  borderline west={3pt}{0pt}{UCASRed},fontupper=\small,left=10pt,
  before upper={{\sffamily\bfseries\color{UCASRed}\faExclamationTriangle\hspace{0.4em}#1.}\ }}
\newtcolorbox{promptbox}[1][Prompt]{enhanced,breakable,
  colback=black!2.5,colframe=black!65,boxrule=0.5pt,arc=3pt,
  fonttitle=\sffamily\bfseries\small,coltitle=white,colbacktitle=black!70,
  title={\faTerminal\hspace{0.45em}#1},fontupper=\ttfamily\footnotesize,
  left=8pt,right=8pt}

% ---------------- theorem-like ----------------
\theoremstyle{definition}
\newtheorem{definition}{Definition}[section]
\newtheorem{proposition}{Proposition}[section]
\newtheorem{remark}{Remark}[section]

% ---------------- pgfplots theme ----------------
\pgfplotscreateplotcyclelist{qlu}{%
  {QLUBlue,mark=*,thick},{UCASRed,mark=square*,thick},{NSCCTeal,mark=triangle*,thick},
  {NSCCOrange,mark=diamond*,thick},{QLUGold,mark=pentagon*,thick},{black!60,mark=o,thick}}
\pgfplotsset{qlu/.style={cycle list name=qlu,
  tick label style={font=\sffamily\scriptsize},label style={font=\sffamily\small},
  legend style={font=\sffamily\scriptsize,draw=black!15,fill=white,fill opacity=.9,
                text opacity=1,rounded corners=1pt},
  grid style={black!8},major grid style={black!10},axis line style={black!45},
  every axis title/.append style={font=\sffamily\small\bfseries}}}

% ---------------- misc helpers ----------------
\newcommand{\best}[1]{\textbf{#1}}
\newcommand{\second}[1]{\underline{#1}}
\newcommand{\up}[1]{{\color{ForestGreen}\scriptsize$\uparrow$#1}}
\newcommand{\down}[1]{{\color{UCASRed}\scriptsize$\downarrow$#1}}
\newcommand{\todo}[1]{{\color{UCASRed}\sffamily\bfseries[TODO: #1]}}
\renewcommand{\arraystretch}{1.12}
\setlength{\parskip}{0pt}
\setlength{\parindent}{1.5em}

\endinput
