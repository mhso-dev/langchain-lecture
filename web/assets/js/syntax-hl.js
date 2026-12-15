/* ==========================================================================
   2027 한국경제신문 × 토스뱅크 LLM 개발자·엔지니어 과정
   공용 VS Code Dark+ (Pylance) 다국어 구문 강조 모듈 (window.CourseSyntaxHL)
   - 웹 교재(app.js)와 16:9 슬라이드(slides.js)가 단일 토크나이저를 100% 공유
   - 지원 언어: Python, SQL, Cypher, Bash/Shell/Dockerfile, JSON, YAML, JS/TS, Traceback
   - 기존 <span class="code-hl" data-tip="..."> 구간과 들여쓰기를 무손실 보존
   ========================================================================== */
(function (global) {
  "use strict";

  const PY_CTRL_KEYWORDS = new Set([
    "if", "elif", "else", "for", "while", "try", "except", "finally", "with",
    "return", "yield", "raise", "break", "continue", "pass", "import", "from",
    "as", "async", "await", "assert", "match", "case", "del"
  ]);

  const PY_DECL_KEYWORDS = new Set([
    "def", "class", "lambda", "and", "or", "not", "in", "is",
    "global", "nonlocal", "True", "False", "None"
  ]);

  const PY_BUILTIN_TYPES = new Set([
    "str", "int", "float", "bool", "dict", "list", "tuple", "set", "bytes",
    "frozenset", "object", "type", "complex", "slice", "range",
    "Exception", "BaseException", "ValueError", "KeyError", "TypeError",
    "RuntimeError", "IndexError", "AttributeError", "ZeroDivisionError",
    "FileNotFoundError", "AssertionError", "StopIteration"
  ]);

  const SHELL_COMMANDS = new Set([
    "uv", "git", "python", "python3", "py", "pip", "jupyter", "streamlit", "pytest",
    "cd", "mkdir", "cp", "mv", "rm", "ls", "echo", "export", "cat", "gh",
    "node", "npx", "curl", "source", "lsof", "psql", "pg_dump", "pg_restore",
    "cypher-shell", "aws", "nginx", "systemctl", "chmod", "chown", "grep", "awk", "sed",
    "claude", "codex", "agy", "npm", "tsc", "docker", "uvicorn", "alembic",
    "Copy-Item", "Get-NetTCPConnection", "Start-Process",
    "FROM", "WORKDIR", "COPY", "RUN", "ENV", "EXPOSE", "CMD", "ENTRYPOINT", "USER", "ARG"
  ]);

  const SHELL_SUBCOMMANDS = new Set([
    "run", "sync", "add", "status", "diff", "log", "branch", "switch",
    "checkout", "worktree", "commit", "push", "pull", "merge", "pr",
    "nbconvert", "clone", "init", "restore", "stash",
    "install", "build", "dev", "test", "compose", "up", "down", "exec", "mcp",
    "upgrade", "revision", "head", "logs", "ps", "restart", "stop", "start"
  ]);

  const JS_TS_KEYWORDS = new Set([
    "import", "from", "export", "default", "const", "let", "var", "function",
    "async", "await", "return", "if", "else", "for", "while", "try", "catch",
    "finally", "throw", "new", "typeof", "instanceof", "in", "of", "switch",
    "case", "break", "continue", "interface", "type", "enum", "implements",
    "extends", "class", "true", "false", "null", "undefined", "void"
  ]);

  const SQL_KEYWORDS = new Set([
    "SELECT", "FROM", "WHERE", "JOIN", "INNER", "LEFT", "RIGHT", "FULL", "OUTER", "CROSS",
    "ON", "GROUP", "BY", "HAVING", "ORDER", "ASC", "DESC", "LIMIT", "OFFSET",
    "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE", "CREATE", "TABLE", "SCHEMA",
    "INDEX", "EXTENSION", "VIEW", "DROP", "ALTER", "IF", "NOT", "EXISTS", "PRIMARY",
    "KEY", "FOREIGN", "REFERENCES", "CHECK", "DEFAULT", "NULL", "AND", "OR", "IN", "IS",
    "AS", "RETURNING", "BEGIN", "COMMIT", "ROLLBACK", "TRANSACTION", "FOR", "CASCADE",
    "WITH", "RECURSIVE", "UNION", "ALL", "DISTINCT", "CASE", "WHEN", "THEN", "ELSE", "END",
    "CONFLICT", "DO", "NOTHING", "USING", "HNSW", "IVFFLAT", "VECTOR", "JSONB",
    "COUNT", "SUM", "AVG", "MIN", "MAX", "COALESCE", "NOW", "CAST", "TRUE", "FALSE", "LIKE", "ILIKE"
  ]);

  const CYPHER_KEYWORDS = new Set([
    "MATCH", "OPTIONAL", "WHERE", "RETURN", "CREATE", "MERGE", "SET", "DELETE", "DETACH",
    "REMOVE", "WITH", "UNWIND", "ORDER", "BY", "ASC", "DESC", "LIMIT", "SKIP", "AS",
    "AND", "OR", "XOR", "NOT", "IN", "IS", "NULL", "TRUE", "FALSE", "DISTINCT",
    "CALL", "YIELD", "ON", "CASE", "WHEN", "THEN", "ELSE", "END", "UNION", "ALL",
    "COUNT", "COLLECT", "SUM", "AVG", "MIN", "MAX", "EXISTS", "CONTAINS", "STARTS", "ENDS",
    "CONSTRAINT", "INDEX", "FOR", "REQUIRE", "UNIQUE"
  ]);

  function escapeHtmlText(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function escapeHtmlAttr(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/"/g, "&quot;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function extractTextAndHighlights(codeEl) {
    let fullText = "";
    const rawRanges = [];
    function walk(node) {
      if (node.nodeType === Node.TEXT_NODE) {
        fullText += node.nodeValue || "";
      } else if (node.nodeType === Node.ELEMENT_NODE) {
        const isHl = node.classList && node.classList.contains("code-hl");
        const start = fullText.length;
        for (let i = 0; i < node.childNodes.length; i++) {
          walk(node.childNodes[i]);
        }
        const end = fullText.length;
        if (isHl && end > start) {
          rawRanges.push({
            start: start,
            end: end,
            tip: (node.getAttribute("data-tip") || "").trim(),
            title: (node.getAttribute("data-tip-title") || "").trim(),
            explicitGroup: (node.getAttribute("data-hl-group") || "").trim()
          });
        }
      }
    }
    walk(codeEl);

    let autoGroupSeq = 0;
    const hlRanges = [];
    for (let i = 0; i < rawRanges.length; i++) {
      const cur = rawRanges[i];
      const prev = i > 0 ? hlRanges[i - 1] : null;
      let groupId = cur.explicitGroup || "";
      let tip = cur.tip;
      let title = cur.title;

      if (!groupId && prev) {
        const gap = fullText.slice(prev[1], cur.start);
        const isAdjacentLine = /^[ \t]*\r?\n[ \t]*$/.test(gap);
        if (isAdjacentLine && ((tip && tip === prev[2]) || (!tip && prev[2]))) {
          groupId = prev[3];
          if (!tip) tip = prev[2];
          if (!title) title = prev[4];
        }
      }
      if (!groupId) {
        autoGroupSeq += 1;
        groupId = "hlg-" + autoGroupSeq;
      }
      hlRanges.push([cur.start, cur.end, tip, groupId, title]);
    }
    return { fullText, hlRanges };
  }

  function scanPythonStringEnd(text, quoteStart, quote) {
    const qLen = quote.length;
    let j = quoteStart + qLen;
    if (qLen === 3) {
      while (j < text.length) {
        if (text[j] === "\\") {
          j += 2;
          continue;
        }
        if (text.startsWith(quote, j)) {
          return j + 3;
        }
        j++;
      }
      return text.length;
    }
    while (j < text.length && text[j] !== "\n") {
      if (text[j] === "\\") {
        j += 2;
        continue;
      }
      if (text[j] === quote) {
        return j + 1;
      }
      j++;
    }
    return j;
  }

  function tokenizeFStringBody(text, bodyStart, bodyEnd, baseOffset, outTokens) {
    let segStart = bodyStart;
    let k = bodyStart;
    while (k < bodyEnd) {
      if (text[k] === "{" && k + 1 < bodyEnd && text[k + 1] === "{") {
        k += 2;
        continue;
      }
      if (text[k] === "}" && k + 1 < bodyEnd && text[k + 1] === "}") {
        k += 2;
        continue;
      }
      if (text[k] === "{") {
        if (k > segStart) {
          outTokens.push([baseOffset + segStart, baseOffset + k, "tok-str"]);
        }
        outTokens.push([baseOffset + k, baseOffset + k + 1, "tok-interp"]);
        let m = k + 1;
        let depth = 1;
        let fmtStart = -1;
        while (m < bodyEnd && depth > 0) {
          const ch = text[m];
          if (ch === "'" || ch === '"') {
            const q = text.startsWith(ch.repeat(3), m) ? ch.repeat(3) : ch;
            m = scanPythonStringEnd(text, m, q);
            continue;
          }
          if (ch === "{" || ch === "(" || ch === "[") {
            depth++;
          } else if (ch === "}" || ch === ")" || ch === "]") {
            depth--;
            if (depth === 0) break;
          } else if (depth === 1 && fmtStart === -1 && ch === ":" && text[m + 1] !== "=") {
            fmtStart = m;
          }
          m++;
        }
        const exprEnd = fmtStart !== -1 ? fmtStart : m;
        if (exprEnd > k + 1) {
          const inner = tokenizePython(text.slice(k + 1, exprEnd), baseOffset + k + 1);
          for (let t = 0; t < inner.length; t++) outTokens.push(inner[t]);
        }
        if (fmtStart !== -1 && m > fmtStart) {
          outTokens.push([baseOffset + fmtStart, baseOffset + m, "tok-str-pfx"]);
        }
        if (m < bodyEnd && text[m] === "}") {
          outTokens.push([baseOffset + m, baseOffset + m + 1, "tok-interp"]);
          k = m + 1;
        } else {
          k = m;
        }
        segStart = k;
        continue;
      }
      k++;
    }
    if (bodyEnd > segStart) {
      outTokens.push([baseOffset + segStart, baseOffset + bodyEnd, "tok-str"]);
    }
  }

  function tokenizePython(text, baseOffset) {
    const off = baseOffset || 0;
    const tokens = [];
    const n = text.length;
    let i = 0;
    let prevSigWord = "";
    let prevSigChar = "";

    while (i < n) {
      const ch = text[i];

      if (ch === "#") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([off + i, off + end, "tok-cmt"]);
        i = end;
        continue;
      }

      if (ch === "@") {
        const lineStart = text.lastIndexOf("\n", i - 1) + 1;
        if (/^[ \t]*$/.test(text.slice(lineStart, i))) {
          const dm = /^@[A-Za-z_][A-Za-z0-9_.]*/.exec(text.slice(i));
          if (dm) {
            tokens.push([off + i, off + i + dm[0].length, "tok-dec"]);
            i += dm[0].length;
            prevSigWord = "";
            prevSigChar = "@";
            continue;
          }
        }
      }

      const prevChar = i > 0 ? text[i - 1] : "";
      if (!/[A-Za-z0-9_]/.test(prevChar)) {
        const pm = /^([fFrRbBuU]{1,2})?(?:("""|''')|("|'))/.exec(text.slice(i));
        if (pm) {
          const pfx = pm[1] || "";
          const quote = pm[2] || pm[3];
          const quoteStart = i + pfx.length;
          const strEnd = scanPythonStringEnd(text, quoteStart, quote);
          if (pfx.length > 0) {
            tokens.push([off + i, off + quoteStart, "tok-str-pfx"]);
          }
          if (pfx.toLowerCase().indexOf("f") !== -1) {
            const qLen = quote.length;
            const hasClosing = strEnd >= quoteStart + qLen * 2 && text.slice(strEnd - qLen, strEnd) === quote;
            const bodyStart = quoteStart + qLen;
            const bodyEnd = hasClosing ? strEnd - qLen : strEnd;
            tokens.push([off + quoteStart, off + bodyStart, "tok-str"]);
            tokenizeFStringBody(text, bodyStart, bodyEnd, off, tokens);
            if (hasClosing) {
              tokens.push([off + bodyEnd, off + strEnd, "tok-str"]);
            }
          } else {
            tokens.push([off + quoteStart, off + strEnd, "tok-str"]);
          }
          i = strEnd;
          prevSigWord = "";
          prevSigChar = '"';
          continue;
        }
      }

      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_]/.test(prevChar)) {
        const nm = /^(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|\d[\d_]*(?:\.[\d_]+)?(?:[eE][+-]?\d[\d_]*)?)/.exec(text.slice(i));
        if (nm) {
          tokens.push([off + i, off + i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          prevSigWord = "";
          prevSigChar = "0";
          continue;
        }
      }

      if (/[A-Za-z_]/.test(ch)) {
        const im = /^[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          const end = i + word.length;
          let look = end;
          while (look < n && (text[look] === " " || text[look] === "\t")) look++;
          const nextCh = look < n ? text[look] : "";

          let cls = "tok-var";
          if (prevSigWord === "def" && prevSigChar !== ".") {
            cls = "tok-fn";
          } else if (prevSigWord === "class" && prevSigChar !== ".") {
            cls = "tok-type";
          } else if (prevSigChar !== "." && PY_CTRL_KEYWORDS.has(word)) {
            cls = "tok-kw-ctrl";
          } else if (prevSigChar !== "." && PY_DECL_KEYWORDS.has(word)) {
            cls = "tok-kw";
          } else if (prevSigChar !== "." && (word === "self" || word === "cls")) {
            cls = "tok-self";
          } else if (PY_BUILTIN_TYPES.has(word) || (/^[A-Z][A-Za-z0-9_]*$/.test(word) && /[a-z]/.test(word))) {
            cls = "tok-type";
          } else if (nextCh === "(") {
            cls = "tok-fn";
          } else if (/^[A-Z][A-Z0-9_]+$/.test(word) && word.length >= 2) {
            cls = "tok-const";
          }

          tokens.push([off + i, off + end, cls]);
          prevSigWord = word;
          prevSigChar = "";
          i = end;
          continue;
        }
      }

      if (ch !== " " && ch !== "\t" && ch !== "\n" && ch !== "\r") {
        prevSigChar = ch;
        prevSigWord = "";
      }
      i++;
    }
    return tokens;
  }

  function tokenizeShell(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    let atCmdStart = true;

    while (i < n) {
      const ch = text[i];
      if (ch === "\n") {
        atCmdStart = true;
        i++;
        continue;
      }
      if (ch === " " || ch === "\t") {
        i++;
        continue;
      }
      if (ch === "#") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === '"' || ch === "'") {
        const end = scanPythonStringEnd(text, i, ch);
        tokens.push([i, end, "tok-str"]);
        atCmdStart = false;
        i = end;
        continue;
      }
      if (ch === "-" && (i === 0 || /\s/.test(text[i - 1]))) {
        const fm = /^--?[A-Za-z0-9_-]+/.exec(text.slice(i));
        if (fm) {
          tokens.push([i, i + fm[0].length, "tok-var"]);
          atCmdStart = false;
          i += fm[0].length;
          continue;
        }
      }
      if (ch === "|" || ch === ";" || (ch === "&" && text[i + 1] === "&")) {
        atCmdStart = true;
        i += ch === "&" ? 2 : 1;
        continue;
      }
      const wm = /^[A-Za-z0-9_./:-]+/.exec(text.slice(i));
      if (wm) {
        const w = wm[0];
        if (atCmdStart && SHELL_COMMANDS.has(w)) {
          tokens.push([i, i + w.length, "tok-fn"]);
          atCmdStart = false;
        } else if (SHELL_SUBCOMMANDS.has(w)) {
          tokens.push([i, i + w.length, "tok-kw"]);
          atCmdStart = false;
        } else if (/^[A-Z_][A-Z0-9_]*=/.test(text.slice(i))) {
          const eqIdx = text.indexOf("=", i);
          tokens.push([i, eqIdx, "tok-var"]);
          i = eqIdx + 1;
          continue;
        } else {
          atCmdStart = false;
        }
        i += w.length;
        continue;
      }
      i++;
    }
    return tokens;
  }

  function tokenizeJson(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if ((ch === "<" || ch === "=" || ch === ">") && (i === 0 || text[i - 1] === "\n")) {
        const cm = /^(?:<<<<<<<|=======|>>>>>>>)[^\n]*/.exec(text.slice(i));
        if (cm) {
          tokens.push([i, i + cm[0].length, "tok-conflict"]);
          i += cm[0].length;
          continue;
        }
      }
      if (ch === '"') {
        const end = scanPythonStringEnd(text, i, '"');
        let look = end;
        while (look < n && (text[look] === " " || text[look] === "\t")) look++;
        tokens.push([i, end, text[look] === ":" ? "tok-var" : "tok-str"]);
        i = end;
        continue;
      }
      if (/[0-9-]/.test(ch)) {
        const nm = /^-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[tfn]/.test(ch)) {
        const bm = /^(?:true|false|null)\b/.exec(text.slice(i));
        if (bm) {
          tokens.push([i, i + bm[0].length, "tok-kw"]);
          i += bm[0].length;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function tokenizeYaml(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const lineEnd = text.indexOf("\n", i);
      const end = lineEnd === -1 ? n : lineEnd;
      const line = text.slice(i, end);

      let j = 0;
      while (j < line.length && (line[j] === " " || line[j] === "\t")) j++;
      if (j < line.length && line[j] === "#") {
        tokens.push([i + j, end, "tok-cmt"]);
        i = end + 1;
        continue;
      }
      if (j < line.length && line[j] === "-" && (j + 1 === line.length || line[j + 1] === " ")) {
        tokens.push([i + j, i + j + 1, "tok-kw-ctrl"]);
        j += 1;
        while (j < line.length && line[j] === " ") j++;
      }

      const keyMatch = /^([A-Za-z0-9_.-]+)(\s*:)/.exec(line.slice(j));
      if (keyMatch) {
        tokens.push([i + j, i + j + keyMatch[1].length, "tok-var"]);
        j += keyMatch[0].length;
      }

      while (j < line.length) {
        const ch = line[j];
        if (ch === "#" && (j === 0 || /\s/.test(line[j - 1]))) {
          tokens.push([i + j, end, "tok-cmt"]);
          break;
        }
        if (ch === '"' || ch === "'") {
          const relEnd = scanPythonStringEnd(line, j, ch);
          tokens.push([i + j, i + relEnd, "tok-str"]);
          j = relEnd;
          continue;
        }
        if (ch === "$" && line[j + 1] === "{") {
          const closeB = line.indexOf("}", j + 2);
          const vEnd = closeB === -1 ? line.length : closeB + 1;
          tokens.push([i + j, i + vEnd, "tok-const"]);
          j = vEnd;
          continue;
        }
        const prevCh = j > 0 ? line[j - 1] : " ";
        if (/[0-9-]/.test(ch) && /[\s:[,=]/.test(prevCh)) {
          const nm = /^-?\d+(?:\.\d+)?(?=\s|$|#|,|])/.exec(line.slice(j));
          if (nm) {
            tokens.push([i + j, i + j + nm[0].length, "tok-num"]);
            j += nm[0].length;
            continue;
          }
        }
        if (/[tTfFnN]/.test(ch) && /[\s:[,=]/.test(prevCh)) {
          const bm = /^(?:true|false|null|True|False|None)\b/.exec(line.slice(j));
          if (bm) {
            tokens.push([i + j, i + j + bm[0].length, "tok-kw"]);
            j += bm[0].length;
            continue;
          }
        }
        j++;
      }

      i = end + 1;
    }
    return tokens;
  }

  function tokenizeTraceback(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "#") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (i === 0 || text[i - 1] === "\n") {
        const tm = /^Traceback \(most recent call last\):/.exec(text.slice(i));
        if (tm) {
          tokens.push([i, i + tm[0].length, "tok-kw-ctrl"]);
          i += tm[0].length;
          continue;
        }
        const em = /^[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception):/.exec(text.slice(i));
        if (em) {
          tokens.push([i, i + em[0].length, "tok-conflict"]);
          i += em[0].length;
          continue;
        }
      }
      if (ch === '"') {
        const end = scanPythonStringEnd(text, i, '"');
        tokens.push([i, end, "tok-str"]);
        i = end;
        continue;
      }
      const lm = /^line \d+/.exec(text.slice(i));
      if (lm) {
        tokens.push([i, i + lm[0].length, "tok-num"]);
        i += lm[0].length;
        continue;
      }
      i++;
    }
    return tokens;
  }

  function tokenizeJsTs(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "/" && text[i + 1] === "/") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "/" && text[i + 1] === "*") {
        const closeIdx = text.indexOf("*/", i + 2);
        const end = closeIdx === -1 ? n : closeIdx + 2;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === '"' || ch === "'" || ch === "`") {
        let j = i + 1;
        while (j < n) {
          if (text[j] === "\\") {
            j += 2;
            continue;
          }
          if (ch !== "`" && text[j] === "\n") break;
          if (text[j] === ch) {
            j++;
            break;
          }
          j++;
        }
        tokens.push([i, j, "tok-str"]);
        i = j;
        continue;
      }
      const prevChar = i > 0 ? text[i - 1] : "";
      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_$]/.test(prevChar)) {
        const nm = /^\d[\d_]*(?:\.[\d_]+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[A-Za-z_$]/.test(ch)) {
        const im = /^[A-Za-z_$][A-Za-z0-9_$]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          const end = i + word.length;
          let look = end;
          while (look < n && (text[look] === " " || text[look] === "\t")) look++;
          const nextCh = look < n ? text[look] : "";
          let cls = "tok-var";
          if (JS_TS_KEYWORDS.has(word)) {
            cls = /^(?:if|else|for|while|try|catch|finally|return|throw|await|async|switch|case|break|continue)$/.test(word)
              ? "tok-kw-ctrl"
              : "tok-kw";
          } else if (/^[A-Z][A-Za-z0-9_]*$/.test(word)) {
            cls = "tok-type";
          } else if (nextCh === "(") {
            cls = "tok-fn";
          }
          tokens.push([i, end, cls]);
          i = end;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function tokenizeSql(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "-" && text[i + 1] === "-") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "/" && text[i + 1] === "*") {
        const closeIdx = text.indexOf("*/", i + 2);
        const end = closeIdx === -1 ? n : closeIdx + 2;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "'") {
        let j = i + 1;
        while (j < n) {
          if (text[j] === "'" && text[j + 1] === "'") {
            j += 2;
            continue;
          }
          if (text[j] === "'") {
            j++;
            break;
          }
          j++;
        }
        tokens.push([i, j, "tok-str"]);
        i = j;
        continue;
      }
      const prevChar = i > 0 ? text[i - 1] : "";
      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_]/.test(prevChar)) {
        const nm = /^\d+(?:\.\d+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[A-Za-z_]/.test(ch)) {
        const im = /^[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          const upper = word.toUpperCase();
          if (SQL_KEYWORDS.has(upper)) {
            tokens.push([i, i + word.length, "tok-kw"]);
          }
          i += word.length;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function tokenizeCypher(text) {
    const tokens = [];
    const n = text.length;
    let i = 0;
    while (i < n) {
      const ch = text[i];
      if (ch === "/" && text[i + 1] === "/") {
        const nl = text.indexOf("\n", i);
        const end = nl === -1 ? n : nl;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "/" && text[i + 1] === "*") {
        const closeIdx = text.indexOf("*/", i + 2);
        const end = closeIdx === -1 ? n : closeIdx + 2;
        tokens.push([i, end, "tok-cmt"]);
        i = end;
        continue;
      }
      if (ch === "'" || ch === '"') {
        const end = scanPythonStringEnd(text, i, ch);
        tokens.push([i, end, "tok-str"]);
        i = end;
        continue;
      }
      if (ch === "$") {
        const pm = /^\$[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (pm) {
          tokens.push([i, i + pm[0].length, "tok-const"]);
          i += pm[0].length;
          continue;
        }
      }
      if (ch === ":") {
        const lm = /^:[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (lm) {
          tokens.push([i, i + lm[0].length, "tok-type"]);
          i += lm[0].length;
          continue;
        }
      }
      const prevChar = i > 0 ? text[i - 1] : "";
      if (/[0-9]/.test(ch) && !/[A-Za-z0-9_]/.test(prevChar)) {
        const nm = /^\d+(?:\.\d+)?/.exec(text.slice(i));
        if (nm) {
          tokens.push([i, i + nm[0].length, "tok-num"]);
          i += nm[0].length;
          continue;
        }
      }
      if (/[A-Za-z_]/.test(ch)) {
        const im = /^[A-Za-z_][A-Za-z0-9_]*/.exec(text.slice(i));
        if (im) {
          const word = im[0];
          const upper = word.toUpperCase();
          const end = i + word.length;
          let look = end;
          while (look < n && (text[look] === " " || text[look] === "\t")) look++;
          if (CYPHER_KEYWORDS.has(upper)) {
            tokens.push([i, end, "tok-kw"]);
          } else if (text[look] === "(") {
            tokens.push([i, end, "tok-fn"]);
          } else {
            tokens.push([i, end, "tok-var"]);
          }
          i = end;
          continue;
        }
      }
      i++;
    }
    return tokens;
  }

  function buildCodeHlOpenTag(hlTuple) {
    const tip = hlTuple[2] || "";
    const groupId = hlTuple[3] || "";
    const title = hlTuple[4] || "";
    let attrs = tip ? ' class="code-hl code-hl-interactive"' : ' class="code-hl"';
    if (groupId) {
      attrs += ` data-hl-group="${escapeHtmlAttr(groupId)}"`;
    }
    if (tip) {
      attrs += ` data-tip="${escapeHtmlAttr(tip)}" tabindex="0" role="button" aria-haspopup="dialog"`;
    }
    if (title) {
      attrs += ` data-tip-title="${escapeHtmlAttr(title)}"`;
    }
    return `<span${attrs}>`;
  }

  function renderTokensWithHighlights(text, tokens, hlRanges) {
    const ptsSet = new Set([0, text.length]);
    for (let i = 0; i < tokens.length; i++) {
      ptsSet.add(tokens[i][0]);
      ptsSet.add(tokens[i][1]);
    }
    for (let i = 0; i < hlRanges.length; i++) {
      ptsSet.add(hlRanges[i][0]);
      ptsSet.add(hlRanges[i][1]);
    }
    const pts = Array.from(ptsSet).sort((a, b) => a - b);

    let htmlOut = "";
    let openHlIdx = -1;
    let tokIdx = 0;
    let hlIdx = 0;

    for (let p = 0; p < pts.length - 1; p++) {
      const a = pts[p];
      const b = pts[p + 1];
      if (a >= b) continue;

      while (hlIdx < hlRanges.length && hlRanges[hlIdx][1] <= a) hlIdx++;
      const activeIdx = hlIdx < hlRanges.length && hlRanges[hlIdx][0] <= a && b <= hlRanges[hlIdx][1] ? hlIdx : -1;

      if (openHlIdx !== activeIdx) {
        if (openHlIdx !== -1) {
          htmlOut += "</span>";
        }
        if (activeIdx !== -1) {
          htmlOut += buildCodeHlOpenTag(hlRanges[activeIdx]);
        }
        openHlIdx = activeIdx;
      }

      while (tokIdx < tokens.length && tokens[tokIdx][1] <= a) tokIdx++;
      const tokCls =
        tokIdx < tokens.length && tokens[tokIdx][0] <= a && b <= tokens[tokIdx][1]
          ? tokens[tokIdx][2]
          : null;

      const escaped = escapeHtmlText(text.slice(a, b));
      if (tokCls) {
        htmlOut += `<span class="${tokCls}">${escaped}</span>`;
      } else {
        htmlOut += escaped;
      }
    }

    if (openHlIdx !== -1) {
      htmlOut += "</span>";
    }
    return htmlOut;
  }

  function normalizeMode(hint, text) {
    const label = String(hint || "").toLowerCase();
    if (label) {
      if (label.includes("cypher") || label.includes("neo4j")) return "cypher";
      if (label.includes("yaml") || label.includes("yml") || label.includes("compose") || label.includes("actions")) return "yaml";
      if (
        label.includes("shell") ||
        label.includes("bash") ||
        label.includes("terminal") ||
        label.includes("powershell") ||
        label.includes("dockerfile") ||
        label === "sh"
      ) {
        return "shell";
      }
      if (label.includes("json") && !label.includes("bash") && !label.includes("python")) return "json";
      if (
        label.includes("typescript") ||
        label.includes("javascript") ||
        label.includes("tsx") ||
        label.includes("jsx") ||
        label === "js" ||
        label === "ts" ||
        label === "jsts"
      ) {
        return "jsts";
      }
      if (label.includes("sql") && !label.includes("python")) return "sql";
      if (label.includes("traceback")) return "traceback";
      if (label.includes("python") || label === "py" || label.includes(".ipynb") || label.includes(".py")) return "python";
    }
    const sample = String(text || "").trim();
    if (!sample) return "python";
    if (/^Traceback \(most recent call last\):/m.test(sample)) return "traceback";
    if (/^\s*(?:MATCH|OPTIONAL\s+MATCH|MERGE|CREATE)\s+\(/im.test(sample)) return "cypher";
    if (/^\s*(?:SELECT|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|CREATE\s+TABLE|WITH\s+RECURSIVE)\b/im.test(sample)) return "sql";
    if (/^\s*[\[{]/.test(sample) && /"\s*:/.test(sample) && !/\bdef\s+\w+/.test(sample)) return "json";
    if (/^\s*(?:import\s+.*\s+from\s+['"]|const\s+\w+\s*=|export\s+(?:default\s+)?function|interface\s+\w+)/m.test(sample)) return "jsts";
    return "python";
  }

  function tokenize(text, mode) {
    const m = String(mode || "python").toLowerCase();
    if (m === "shell" || m === "bash" || m === "sh") return tokenizeShell(text);
    if (m === "json") return tokenizeJson(text);
    if (m === "yaml" || m === "yml") return tokenizeYaml(text);
    if (m === "jsts" || m === "js" || m === "ts" || m === "javascript" || m === "typescript") return tokenizeJsTs(text);
    if (m === "sql") return tokenizeSql(text);
    if (m === "cypher") return tokenizeCypher(text);
    if (m === "traceback") return tokenizeTraceback(text);
    return tokenizePython(text, 0);
  }

  function normalizePlainCodeHighlights(codeEl) {
    let seq = 0;
    const spans = Array.from(codeEl.querySelectorAll("span.code-hl"));
    for (let i = 0; i < spans.length; i++) {
      const el = spans[i];
      const tip = (el.getAttribute("data-tip") || "").trim();
      const prev = i > 0 ? spans[i - 1] : null;
      let groupId = (el.getAttribute("data-hl-group") || "").trim();
      if (!groupId && prev) {
        const prevTip = (prev.getAttribute("data-tip") || "").trim();
        let between = "";
        let curNode = prev.nextSibling;
        while (curNode && curNode !== el) {
          between += curNode.textContent || "";
          curNode = curNode.nextSibling;
        }
        if (/^[ \t]*\r?\n[ \t]*$/.test(between) && ((tip && tip === prevTip) || (!tip && prevTip))) {
          groupId = prev.getAttribute("data-hl-group") || "";
          if (!tip && prevTip) {
            el.setAttribute("data-tip", prevTip);
          }
        }
      }
      if (!groupId) {
        seq += 1;
        groupId = "hlg-plain-" + seq;
      }
      el.setAttribute("data-hl-group", groupId);
      if ((el.getAttribute("data-tip") || "").trim()) {
        el.classList.add("code-hl-interactive");
        el.setAttribute("tabindex", "0");
        el.setAttribute("role", "button");
        el.setAttribute("aria-haspopup", "dialog");
      }
    }
  }

  function highlightCodeElement(codeEl, modeHint) {
    if (!codeEl || codeEl.dataset.vscodeHighlighted === "1") return false;
    const { fullText, hlRanges } = extractTextAndHighlights(codeEl);
    if (!fullText) return false;
    const mode = normalizeMode(modeHint || codeEl.getAttribute("data-lang") || "", fullText);
    const tokens = tokenize(fullText, mode);
    const rendered = renderTokensWithHighlights(fullText, tokens, hlRanges);
    const probe = document.createElement("code");
    probe.innerHTML = rendered;
    if (probe.textContent === fullText) {
      codeEl.innerHTML = rendered;
      codeEl.dataset.vscodeHighlighted = "1";
      codeEl.dataset.highlighted = "1";
      return true;
    }
    normalizePlainCodeHighlights(codeEl);
    return false;
  }

  global.CourseSyntaxHL = {
    escapeHtmlText,
    escapeHtmlAttr,
    extractTextAndHighlights,
    renderTokensWithHighlights,
    normalizePlainCodeHighlights,
    normalizeMode,
    tokenize,
    tokenizePython,
    tokenizeShell,
    tokenizeJson,
    tokenizeYaml,
    tokenizeJsTs,
    tokenizeSql,
    tokenizeCypher,
    tokenizeTraceback,
    highlightCodeElement
  };
})(typeof window !== "undefined" ? window : globalThis);
