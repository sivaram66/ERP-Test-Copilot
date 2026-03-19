"use client";

import { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { 
  Terminal, MessageSquare, FileJson, Settings, 
  LogOut, UploadCloud, Send, Paperclip, CheckCircle2 
} from "lucide-react";

export default function DashboardPage() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Security & State
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [activeTab, setActiveTab] = useState<"chat" | "generate">("chat");
  const [isUploading, setIsUploading] = useState(false);
  const [activeFile, setActiveFile] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // 1. THE BOUNCER: Check if user is logged in
  useEffect(() => {
    const session = localStorage.getItem("erp_session");
    if (!session) {
      router.push("/login"); // Kick them out if not logged in
    } else {
      setIsAuthenticated(true);
    }
  }, [router]);

  // 2. THE UPLOADER: Send PDF to FastAPI
  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setActiveFile(file.name);

    const formData = new FormData();
    formData.append("file", file);

    try {
      // Sending to your Python Backend!
      const res = await fetch("http://localhost:8000/api/documents/upload", {
        method: "POST",
        body: formData,
      });
      
      if (!res.ok) throw new Error("Upload failed");
      
      setIsUploading(false);
    } catch (error) {
      console.error(error);
      setIsUploading(false);
      setActiveFile(null);
      alert("Failed to connect to backend. Is FastAPI running?");
    }
  };

  // 3. THE CHAT/GENERATOR: Send prompt to FastAPI
  const handleSendMessage = async () => {
    if (!query || !activeFile) return;
    
    setIsLoading(true);
    const userQuery = query;
    setQuery(""); // Clear input
    setResponse(null);

    // Determine which endpoint to hit based on the active tab
    const endpoint = activeTab === "chat" ? "/api/chat" : "/api/generate";

    try {
      const res = await fetch(`http://localhost:8000${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: userQuery }),
      });

      const data = await res.json();
      
      // If generating JSON, format it nicely. Otherwise, just show the chat text.
      if (activeTab === "generate") {
        setResponse(JSON.stringify(data, null, 2));
      } else {
        setResponse(data.answer || data.response);
      }
    } catch (error) {
      console.error(error);
      setResponse("Error connecting to the AI. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Prevent flashing the dashboard before redirecting
  if (!isAuthenticated) return null; 

  const handleLogout = () => {
    localStorage.removeItem("erp_session");
    router.push("/login");
  };

  return (
    <div className="flex h-[calc(100vh-64px)] w-full overflow-hidden">
      
      {/* --- SIDEBAR --- */}
      <aside className="w-64 flex flex-col border-r border-white/10 bg-white/[0.02] backdrop-blur-xl z-20">
        <div className="flex-1 py-6 px-4 space-y-2">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-4 px-2">Workspace</p>
          
          <button onClick={() => { setActiveTab("chat"); setResponse(null); }} className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${activeTab === "chat" ? "bg-primary/10 text-primary border border-primary/20" : "text-slate-400 hover:bg-white/5 hover:text-white"}`}>
            <MessageSquare className="w-5 h-5" />
            <span className="font-medium">Chat with Docs</span>
          </button>

          <button onClick={() => { setActiveTab("generate"); setResponse(null); }} className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${activeTab === "generate" ? "bg-primary/10 text-primary border border-primary/20" : "text-slate-400 hover:bg-white/5 hover:text-white"}`}>
            <FileJson className="w-5 h-5" />
            <span className="font-medium">Generate Tests</span>
          </button>
        </div>

        <div className="p-4 border-t border-white/10 space-y-2">
          <button className="w-full flex items-center gap-3 px-4 py-2 rounded-lg text-slate-400 hover:bg-white/5 hover:text-white transition-colors">
            <Settings className="w-4 h-4" />
            <span className="text-sm">Settings</span>
          </button>
          <button onClick={handleLogout} className="w-full flex items-center gap-3 px-4 py-2 rounded-lg text-red-400 hover:bg-red-400/10 transition-colors">
            <LogOut className="w-4 h-4" />
            <span className="text-sm">Sign Out</span>
          </button>
        </div>
      </aside>

      {/* --- MAIN CONTENT AREA --- */}
      <main className="flex-1 flex flex-col relative bg-[#0f111a]/50">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-primary/5 blur-[120px] rounded-full pointer-events-none" />

        {/* TOP HEADER */}
        <header className="h-20 border-b border-white/10 flex items-center justify-between px-8 bg-white/[0.01] backdrop-blur-sm z-10">
          <div>
            <h1 className="text-xl font-bold text-white">{activeTab === "chat" ? "Document Intelligence" : "Test Case Generator"}</h1>
            <p className="text-sm text-slate-400">{activeTab === "chat" ? "Ask questions about your ERP manual." : "Create strict JSON test scenarios."}</p>
          </div>

          <div className="flex items-center gap-4">
            {/* Hidden File Input */}
            <input type="file" className="hidden" ref={fileInputRef} accept=".pdf" onChange={handleFileUpload} />
            
            {activeFile && !isUploading ? (
              <div className="flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 px-4 py-2 rounded-full text-sm font-medium">
                <CheckCircle2 className="w-4 h-4" /> {activeFile} Ready
              </div>
            ) : (
              <button onClick={() => fileInputRef.current?.click()} disabled={isUploading} className="flex items-center gap-2 bg-white/5 hover:bg-white/10 border border-white/10 text-white px-4 py-2 rounded-full text-sm font-medium transition-all">
                {isUploading ? (
                  <span className="flex items-center gap-2 text-primary">
                    <span className="animate-spin h-4 w-4 border-2 border-primary border-t-transparent rounded-full"></span> Processing...
                  </span>
                ) : (
                  <><UploadCloud className="w-4 h-4 text-primary" /> Upload ERP Manual</>
                )}
              </button>
            )}
          </div>
        </header>

        {/* CHAT / OUTPUT AREA */}
        <div className="flex-1 overflow-y-auto p-8 z-10">
          <div className="max-w-3xl mx-auto flex flex-col gap-6">
            
            {/* AI Response Box */}
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="bg-white/[0.03] border border-white/10 p-6 rounded-2xl shadow-lg backdrop-blur-sm">
              <div className="flex items-center gap-4 mb-4">
                <div className="bg-primary/20 p-2 rounded-lg border border-primary/30">
                  <Terminal className="w-5 h-5 text-primary" />
                </div>
                <div>
                  <h3 className="font-semibold text-lg text-white">System Output</h3>
                  <p className="text-sm text-slate-400">{isLoading ? "Processing your request..." : "Ready"}</p>
                </div>
              </div>
              
              {isLoading ? (
                <div className="flex gap-1 items-center py-4">
                   <div className="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                   <div className="w-2 h-2 bg-primary rounded-full animate-bounce delay-100"></div>
                   <div className="w-2 h-2 bg-primary rounded-full animate-bounce delay-200"></div>
                </div>
              ) : response ? (
                activeTab === "generate" ? (
                  <pre className="text-emerald-400 text-sm overflow-x-auto bg-black/50 p-4 rounded-xl border border-white/5">{response}</pre>
                ) : (
                  <p className="text-slate-300 leading-relaxed text-sm whitespace-pre-wrap">{response}</p>
                )
              ) : (
                <p className="text-slate-500 italic text-sm">Upload a document and send a message to begin.</p>
              )}
            </motion.div>

          </div>
        </div>

        {/* INPUT BAR */}
        <div className="p-6 bg-transparent z-10">
          <div className="max-w-3xl mx-auto relative">
            <div className="absolute inset-y-0 left-0 flex items-center pl-4 pointer-events-none text-slate-500">
              <Paperclip className="w-5 h-5" />
            </div>
            <input 
              type="text" value={query} onChange={(e) => setQuery(e.target.value)} disabled={!activeFile || isLoading}
              className="w-full bg-white/[0.03] border border-white/10 rounded-2xl py-4 pl-12 pr-16 text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-primary/50 focus:border-primary/50 transition-all shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
              placeholder={activeFile ? "Type your prompt here..." : "Please upload a document first..."}
              onKeyDown={(e) => { if (e.key === 'Enter') handleSendMessage(); }}
            />
            <button 
              onClick={handleSendMessage} disabled={!query || !activeFile || isLoading}
              className="absolute inset-y-2 right-2 flex items-center justify-center w-10 h-10 rounded-xl bg-primary hover:bg-blue-600 disabled:bg-white/10 disabled:text-slate-500 text-white transition-colors shadow-[0_0_15px_rgba(59,130,246,0.3)] disabled:shadow-none"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>

      </main>
    </div>
  );
}