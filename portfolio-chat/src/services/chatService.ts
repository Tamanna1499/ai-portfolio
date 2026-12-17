import type { Message, MatchResult, Conversation } from "../types";

const API_URL = import.meta.env.VITE_API_URL as string | undefined;
// console.log("API_URL:", API_URL);

let conversationPromise: Promise<any> | null = null;

const MOCK_REPLIES: { match: RegExp; reply: string }[] = [
  {
    match: /stack|tech|skill|tools/i,
    reply:
      "Tamanna works Angular-first across the full stack: Angular and React on the front, Node.js/Express and Neo4j behind them, plus TypeScript, RxJS and OpenAI APIs for AI features.",
  },
  {
    match: /project|built|work|product/i,
    reply:
      "At Culturro she builds two production products: Risely, an AI-powered leadership coaching platform, and SocialHQ, an AI-powered LinkedIn content platform.",
  },
  {
    match: /contact|hire|reach|email/i,
    reply:
      "The best way to reach Tamanna is through the contact links on this portfolio. This is a mock reply; real contact details will arrive with the backend.",
  },
];

const FALLBACK =
  "This is a placeholder answer. Once the Python backend is connected, I'll respond with real details about Tamanna's work, skills and experience.";

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

/**
 * Single integration point for the backend.
 * Swap the mock branch for the REST call by setting VITE_API_URL.
 * Expected contract: POST {API_URL}/chat  { messages: Message[] } -> { reply: string }
 */
export async function sendMessage(
  history: Message[],
  visitorId: string,
  conversationId: string,
  onChunk: (chunk: string) => void
): Promise<string> {
  if (API_URL) {
    const res = await fetch(`${API_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ 
        visitor_id: visitorId,
        conversation_id: conversationId,
        question: history[history.length - 1].content 
      }),
    });
    if (!res.ok) throw new Error(`Request failed: ${res.status}`);

    // Streaming the output
    const reader = res.body?.getReader();
    if(!reader)  throw new Error("Streaming not supported");
    const decoder = new TextDecoder();
    let fullAnswer = "";
    while(true) {
      const { done, value } = await reader.read();
      if(done) break;
      const chunk = decoder.decode(value, {stream:  true});

      fullAnswer += chunk;
      onChunk(chunk);
    }
    return fullAnswer;
  }
  await wait(1200);
  const last = history[history.length - 1]?.content ?? "";
  const reply = MOCK_REPLIES.find((m) => m.match.test(last))?.reply ?? FALLBACK;

  onChunk(reply);
  return reply;
}


export async function matchJob(jobDescription: string): Promise<MatchResult> {
  if (API_URL) {
    const res = await fetch(`${API_URL}/match`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ job_description: jobDescription }),
    });
    if (!res.ok) throw new Error(`Request failed: ${res.status}`);
    return (await res.json()) as MatchResult;
  }

  await wait(1500);
  return {
    score: 0,
    matched_skills: [],
    missing_skills: [],
    summary: "",
    candidate_name: "",
    experience_requirement_met: null,
  };
}

export function getVisitorId(): string {
  let visitorId = localStorage.getItem("visitor_id");

  if(!visitorId){
    visitorId = crypto.randomUUID();
    localStorage.setItem("visitor_id", visitorId);
  }

  return visitorId;
}

export async function createConversation() {
  const visitorId = getVisitorId();

  const res = await fetch(`${API_URL}/conversations`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      visitor_id: visitorId,
    }),
  });

  if(!res.ok) {
    throw new Error(`Failed to create conversation: ${res.status}`);
  }

  return await res.json();
}

export function getOrCreateConversation() {
  const existingId = sessionStorage.getItem("conversation_id");

  if(existingId) {
    return Promise.resolve({id: existingId});
  }

  if(!conversationPromise) {
    conversationPromise = createConversation()
      .then((conversation) => {
        sessionStorage.setItem(
          "conversation_id",
          conversation.id
        );

        return conversation;
      })
      .finally(() => {
        conversationPromise = null;
      });
  }
  return conversationPromise;
}

export async function getMessages(
  visitorId: string,
  conversationId: string
): Promise <Message[]> {
  const res = await fetch(
    `${API_URL}/conversations/${conversationId}/messages?visitor_id=${encodeURIComponent(visitorId)}`
  );

  if(!res.ok) {
    throw new Error(`Failed to fetch messages: ${res.status}`);
  }

  const data = await res.json();

  return data.map((message: any) => ({
    id: message.id,
    role: message.role,
    content: message.content
  }));
}

export async function getConversations(
  visitorId:string
): Promise<Conversation[]> {
  const res = await fetch(
    `${API_URL}/conversations?visitor_id=${encodeURIComponent(visitorId)}`
  );

  if(!res.ok){
    throw new Error(`Failed to fetch conversations: ${res.status}`);
  }

  return await res.json();
}

export async function deleteConversation(
  visitorId: string,
  conversationId: string
): Promise<void> {
  const res = await fetch(
    `${API_URL}/conversations/${conversationId}?visitor_id=${encodeURIComponent(visitorId)}`,
    {
      method: "DELETE",
    }
  );

  if(!res.ok) {
    throw new Error(`Failed to delete conversation: ${res.status}`);
  }
}