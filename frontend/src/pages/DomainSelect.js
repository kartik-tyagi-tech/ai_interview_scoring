import React from "react";
import { useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";

function DomainSelect() {
  const navigate = useNavigate();

  const domains = [
    {
      id: "dsa",
      title: "Data Structures & Algorithms",
      desc: "Practice standard DSA questions like Arrays, Trees, Maps, and dynamic programming.",
      icon: "💻"
    },
    {
      id: "oop",
      title: "Object-Oriented Programming",
      desc: "Test your knowledge of Classes, Inheritance, Polymorphism, and SOLID principles.",
      icon: "🏗️"
    },
    {
      id: "dbms",
      title: "Database Management",
      desc: "Practice SQL, Database Normalization, ACID properties, and Transactions.",
      icon: "🗄️"
    },
    {
      id: "system_design",
      title: "System Design",
      desc: "Ace architectural interviews involving Load Balancers, Sharding, and Microservices.",
      icon: "🌐"
    },
    {
      id: "behavioral",
      title: "Behavioral & HR",
      desc: "Practice the STAR method, conflict resolution, and leadership questions.",
      icon: "🤝"
    }
  ];

  const handleSelectDomain = (domainId) => {
    navigate("/practice", { state: { domain: domainId } });
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar />
      <main className="mx-auto flex w-full max-w-5xl flex-col items-center justify-center px-6 py-12 md:py-24">
        <div className="text-center">
          <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            Choose your Interview Domain
          </h1>
          <p className="mt-4 text-lg text-slate-600">
            Select the topic you want to practice. The AI will adapt the questions dynamically.
          </p>
        </div>

        <div className="mt-12 grid w-full gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {domains.map((domain) => (
            <button
              key={domain.id}
              onClick={() => handleSelectDomain(domain.id)}
              className="group flex flex-col items-start rounded-2xl border border-slate-200 bg-white p-6 text-left shadow-sm transition hover:border-indigo-500 hover:ring-1 hover:ring-indigo-500"
            >
              <span className="mb-4 text-4xl">{domain.icon}</span>
              <h3 className="text-xl font-semibold text-slate-900 group-hover:text-indigo-600">
                {domain.title}
              </h3>
              <p className="mt-2 text-sm leading-6 text-slate-600">
                {domain.desc}
              </p>
            </button>
          ))}
        </div>
      </main>
    </div>
  );
}

export default DomainSelect;
