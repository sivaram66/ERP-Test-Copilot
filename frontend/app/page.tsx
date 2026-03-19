"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import { ArrowRight, Bot, ShieldCheck, Zap } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="flex flex-col items-center justify-center flex-1 w-full px-4 overflow-hidden relative">
      
      {/* Subtle Background Glow */}
      <div className="absolute top-1/3 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] bg-primary/20 blur-[120px] rounded-full pointer-events-none" />

      <motion.div 
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
        className="text-center z-10 max-w-4xl mt-20"
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/5 border border-white/10 text-primary text-sm font-medium mb-6">
          <span className="flex h-2 w-2 rounded-full bg-primary animate-pulse"></span>
          Enterprise RAG Pipeline Active
        </div>
        
        <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight mb-6 text-white drop-shadow-lg">
          Automate ERP Testing with <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary to-blue-400">AI Precision.</span>
        </h1>
        
        <p className="text-lg md:text-xl text-slate-400 mb-10 max-w-2xl mx-auto leading-relaxed">
          Upload your Oracle or SAP documentation. Instantly generate strict, production-ready JSON test cases and chat securely with your proprietary data.
        </p>
        
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <Link 
            href="/signup" 
            className="flex items-center gap-2 bg-primary hover:bg-blue-600 text-white px-8 py-4 rounded-full font-semibold transition-all shadow-[0_0_30px_rgba(59,130,246,0.4)] hover:shadow-[0_0_40px_rgba(59,130,246,0.6)] hover:-translate-y-1"
          >
            Start Generating Free <ArrowRight className="w-5 h-5" />
          </Link>
          <Link 
            href="/login" 
            className="flex items-center gap-2 bg-white/5 hover:bg-white/10 border border-white/10 text-white px-8 py-4 rounded-full font-semibold transition-all backdrop-blur-sm"
          >
            View Live Demo
          </Link>
        </div>
      </motion.div>

      {/* Feature Highlights */}
      <motion.div 
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.2, ease: "easeOut" }}
        className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-32 max-w-5xl w-full pb-20 z-10"
      >
        <FeatureCard 
          icon={<Bot className="w-8 h-8 text-primary" />}
          title="Hybrid Search Engine"
          description="Combines BM25 exact keyword matching with Pinecone semantic search to never miss a Transaction Code."
        />
        <FeatureCard 
          icon={<ShieldCheck className="w-8 h-8 text-primary" />}
          title="Zero Hallucinations"
          description="Mathematically graded by RAGAS. Scored 100% on Faithfulness and Context Precision."
        />
        <FeatureCard 
          icon={<Zap className="w-8 h-8 text-primary" />}
          title="Strict JSON Output"
          description="Powered by LangChain Pydantic parsers to directly integrate into your CI/CD pipelines."
        />
      </motion.div>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode, title: string, description: string }) {
  return (
    <div className="p-6 rounded-2xl bg-white/[0.03] border border-white/10 hover:bg-white/[0.05] transition-colors flex flex-col items-center text-center">
      <div className="mb-4 p-3 bg-white/[0.05] rounded-xl border border-white/5">
        {icon}
      </div>
      <h3 className="text-xl font-bold text-white mb-2">{title}</h3>
      <p className="text-slate-400 leading-relaxed text-sm">{description}</p>
    </div>
  );
}