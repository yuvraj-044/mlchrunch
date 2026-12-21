"use client";

import React, { useEffect, useState } from "react";
import type { LessonCodeBlock } from "@/lib/types";

interface CodeBlockProps {
  code: LessonCodeBlock;
  onToast: (msg: string) => void;
}

export function CodeBlock({ code, onToast }: CodeBlockProps) {
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setCopied(false);
  }, [code.snippet]);

  async function handleCopy() {
    try {
      await navigator.clipboard?.writeText(code.snippet);
      setCopied(true);
      onToast("Code copied ✓");
      setTimeout(() => setCopied(false), 1800);
    } catch {
      onToast("Copy unavailable in this browser");
    }
  }

  return (
    <div className="code-block">
      <div className="cb-head">
        <span>
          {code.title} · {code.language}
        </span>
        <button type="button" className="cb-copy" onClick={handleCopy}>
          {copied ? "Copied ✓" : "Copy"}
        </button>
      </div>
      <pre>
        <code>{code.snippet}</code>
      </pre>
    </div>
  );
}
