
import { useState } from "react";
import axios from "axios";
import {
  MessageCircle,
  Search,
  Activity,
  Send,
  HeartPulse,
  Pill,
  Loader2,
  AlertCircle,
} from "lucide-react";

const API = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

function App() {
  const [activeTab, setActiveTab] = useState("chat");
  const [question, setQuestion] = useState("");
  const [chatAnswer, setChatAnswer] = useState(null);
  const [chatLoading, setChatLoading] = useState(false);

  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [searchLoading, setSearchLoading] = useState(false);

  const [symptoms, setSymptoms] = useState("");
  const [symptomAnswer, setSymptomAnswer] = useState(null);
  const [symptomLoading, setSymptomLoading] = useState(false);

  const [error, setError] = useState("");

  const tabs = [
    { id: "chat", label: "AI Chatbot", icon: MessageCircle },
    { id: "symptoms", label: "Symptom Assistant", icon: Activity },
    { id: "medicine", label: "Medicine Search", icon: Search },
  ];

  const sendQuestion = async () => {
    if (question.trim().length < 2) return;

    setChatLoading(true);
    setError("");
    setChatAnswer(null);

    try {
      const response = await axios.post(`${API}/medicines/chat`, {
        question: question.trim(),
      });

      setChatAnswer(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Could not connect to the backend. Please check that the server is running."
      );
    } finally {
      setChatLoading(false);
    }
  };

  const searchMedicine = async () => {
    if (searchQuery.trim().length < 2) return;

    setSearchLoading(true);
    setError("");
    setSearchResults([]);

    try {
      const response = await axios.get(`${API}/medicines/search`, {
        params: { q: searchQuery.trim() },
      });

      setSearchResults(response.data.results || []);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Medicine search failed."
      );
    } finally {
      setSearchLoading(false);
    }
  };

  const submitSymptoms = async () => {
    if (symptoms.trim().length < 3) return;

    setSymptomLoading(true);
    setError("");
    setSymptomAnswer(null);

    try {
      const response = await axios.post(`${API}/medicines/symptoms`, {
        symptoms: symptoms.trim(),
      });
      setSymptomAnswer(response.data.guidance);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Could not connect to the backend. Please check that the server is running."
      );
    } finally {
      setSymptomLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-5 py-5 flex items-center gap-3">
          <div className="bg-teal-600 text-white p-3 rounded-xl">
            <HeartPulse size={27} />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              MediFind AI
            </h1>
            <p className="text-sm text-slate-500">
              Your Medical Information Assistant
            </p>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-5 py-8">
        <section className="mb-8">
          <h2 className="text-3xl font-bold text-slate-900">
            Welcome to MediFind AI
          </h2>
          <p className="mt-2 text-slate-600">
            Ask medical information questions, explore symptoms,
            and search your uploaded medicine documents.
          </p>
        </section>

        <nav className="flex flex-wrap gap-3 mb-8">
          {tabs.map((tab) => {
            const Icon = tab.icon;

            return (
              <button
                key={tab.id}
                onClick={() => {
                  setActiveTab(tab.id);
                  setError("");
                }}
                className={`flex items-center gap-2 px-5 py-3 rounded-xl font-medium transition ${
                  activeTab === tab.id
                    ? "bg-teal-600 text-white shadow"
                    : "bg-white text-slate-600 border border-slate-200 hover:bg-teal-50"
                }`}
              >
                <Icon size={19} />
                {tab.label}
              </button>
            );
          })}
        </nav>

        {error && (
          <div className="mb-5 p-4 rounded-xl bg-red-50 text-red-700 flex gap-2">
            <AlertCircle size={20} />
            {error}
          </div>
        )}

        {activeTab === "chat" && (
          <section className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center gap-3 mb-5">
              <MessageCircle className="text-teal-600" size={26} />
              <h3 className="text-xl font-bold">AI Medical Chatbot</h3>
            </div>

            <p className="text-slate-500 mb-5">
              Ask questions about information in your uploaded documents.
            </p>

            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Example: What are essential medicines?"
              className="w-full min-h-32 p-4 border border-slate-300 rounded-xl outline-none focus:ring-2 focus:ring-teal-500"
            />

            <button
              onClick={sendQuestion}
              disabled={chatLoading || question.trim().length < 2}
              className="mt-4 flex items-center gap-2 bg-teal-600 text-white px-6 py-3 rounded-xl hover:bg-teal-700 disabled:opacity-50"
            >
              {chatLoading ? (
                <Loader2 className="animate-spin" size={19} />
              ) : (
                <Send size={19} />
              )}
              {chatLoading ? "Thinking..." : "Ask AI"}
            </button>

            {chatAnswer && (
              <div className="mt-7 p-5 bg-teal-50 rounded-xl">
                <h4 className="font-bold text-teal-900 mb-3">
                  AI Answer
                </h4>

                <p className="whitespace-pre-wrap leading-7">
                  {chatAnswer.answer}
                </p>

                {chatAnswer.sources?.length > 0 && (
                  <div className="mt-5 border-t border-teal-200 pt-4">
                    <h5 className="font-semibold mb-2">Sources</h5>
                    {chatAnswer.sources.map((source, index) => (
                      <p key={index} className="text-sm text-slate-600">
                        {source.filename} — Chunk {source.chunk_index}
                      </p>
                    ))}
                  </div>
                )}
              </div>
            )}
          </section>
        )}

        {activeTab === "medicine" && (
          <section className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center gap-3 mb-5">
              <Pill className="text-teal-600" size={26} />
              <h3 className="text-xl font-bold">Medicine Search</h3>
            </div>

            <p className="text-slate-500 mb-5">
              Search medicine information in your uploaded documents.
            </p>

            <div className="flex flex-col sm:flex-row gap-3">
              <input
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") searchMedicine();
                }}
                placeholder="Enter medicine or topic..."
                className="flex-1 p-4 border border-slate-300 rounded-xl outline-none focus:ring-2 focus:ring-teal-500"
              />

              <button
                onClick={searchMedicine}
                disabled={searchLoading || searchQuery.trim().length < 2}
                className="bg-teal-600 text-white px-6 py-3 rounded-xl hover:bg-teal-700 disabled:opacity-50"
              >
                {searchLoading ? "Searching..." : "Search"}
              </button>
            </div>

            <div className="mt-6 space-y-4">
              {searchResults.map((item, index) => (
                <article
                  key={index}
                  className="p-5 bg-slate-50 border border-slate-200 rounded-xl"
                >
                  <p className="text-sm font-semibold text-teal-700 mb-2">
                    {item.source || "Uploaded document"}
                  </p>
                  <p className="whitespace-pre-wrap leading-7 text-slate-700">
                    {item.content || JSON.stringify(item)}
                  </p>
                </article>
              ))}

              {!searchLoading &&
                searchResults.length === 0 &&
                searchQuery && (
                  <p className="text-slate-500">
                    No matching results found.
                  </p>
                )}
            </div>
          </section>
        )}

        {activeTab === "symptoms" && (
          <section className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center gap-3 mb-5">
              <Activity className="text-teal-600" size={26} />
              <h3 className="text-xl font-bold">Symptom Assistant</h3>
            </div>

            <p className="text-slate-500 mb-5">
              Describe your symptoms to get started.
            </p>

            <textarea
              value={symptoms}
              onChange={(e) => setSymptoms(e.target.value)}
              placeholder="Describe your symptoms..."
              className="w-full min-h-32 p-4 border border-slate-300 rounded-xl outline-none focus:ring-2 focus:ring-teal-500"
            />

            <button
              onClick={submitSymptoms}
              disabled={symptomLoading || symptoms.trim().length < 3}
              className="mt-4 flex items-center gap-2 bg-teal-600 text-white px-6 py-3 rounded-xl hover:bg-teal-700 disabled:opacity-50"
            >
              {symptomLoading && <Loader2 className="animate-spin" size={19} />}
              {symptomLoading ? "Analyzing..." : "Submit Symptoms"}
            </button>

            {symptomAnswer && (
              <div className="mt-6 p-5 bg-amber-50 text-amber-900 rounded-xl whitespace-pre-wrap leading-7">
                <p>{symptomAnswer}</p>
              </div>
            )}

            <p className="mt-5 text-sm text-slate-500">
              This tool does not diagnose conditions or prescribe
              medicines. For severe or rapidly worsening symptoms,
              seek urgent medical care.
            </p>
          </section>
        )}

        <footer className="mt-10 text-center text-sm text-slate-500">
          MediFind AI | Medical information support, not a substitute
          for professional medical advice.
        </footer>
      </main>
    </div>
  );
}

export default App;
