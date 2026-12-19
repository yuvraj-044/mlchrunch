"use client";

import Link from "next/link";
import React from "react";
import { BrandLogo } from "./BrandLogo";

export function SimpleHeader({ ctaHref = "/learn/how-netflix-picks-your-next-show", ctaLabel = "Start free lesson" }: { ctaHref?: string; ctaLabel?: string }) {
  return (
    <header className="topbar">
      <Link href="/" className="brand">
        <BrandLogo size={30} />
        <span>
          Byte<span style={{ color: "var(--acc)" }}>ML</span>
        </span>
      </Link>
      <div className="sp" />
      <div className="hright">
        <Link href="/curriculum" className="nav-pill">Curriculum</Link>
        <Link href="/glossary" className="nav-pill">Glossary</Link>
        <Link href="/workspace" className="nav-pill">Workspace</Link>
        <Link href={ctaHref} className="btn ghost small">
          {ctaLabel}
        </Link>
      </div>
    </header>
  );
}
