import React from "react";
import { useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import Hero from "../components/Hero";
import FeatureCard from "../components/FeatureCard";

function Home() {
  const navigate = useNavigate();
  const features = [
    {
      title: "Voice Intelligence",
      description: "Capture spoken answers and convert them to clear transcripts for detailed practice review."
    },
    {
      title: "Smart Scoring",
      description: "Get multi-dimensional scoring for clarity, fluency, relevance, confidence, and final performance."
    },
    {
      title: "Adaptive Difficulty",
      description: "Interview questions progress with your performance to simulate realistic interview pressure."
    }
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar />
      <Hero
        onStartPractice={() => navigate("/practice")}
        onViewDemo={() => navigate("/demo")}
      />

      <section className="mx-auto w-full max-w-6xl px-6 pb-16 md:pb-24">
        <div className="grid gap-6 md:grid-cols-3">
          {features.map((feature) => (
            <FeatureCard
              key={feature.title}
              title={feature.title}
              description={feature.description}
            />
          ))}
        </div>
      </section>
    </div>
  );
}

export default Home;