import React from "react";

function FeatureCard({ title, description }) {
  return (
    <article className="rounded border border-white/5 bg-white/5 p-6 transition duration-300 hover:bg-white/10 hover:border-indigo-500/30">
      <h3 className="text-lg font-mono font-semibold tracking-tight text-white">{title}</h3>
      <p className="mt-3 text-sm leading-6 text-slate-400">{description}</p>
    </article>
  );
}

export default FeatureCard;
