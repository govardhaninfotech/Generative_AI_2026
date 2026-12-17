# Session 2 — Official Documentation
1. Agents overview: https://docs.langchain.com/oss/python/langchain/agents
2. create_agent reference: https://reference.langchain.com/python/langchain/agents/factory/create_agent
3. Tools guide: https://docs.langchain.com/oss/python/langchain/tools
4. Tool calling concepts: https://docs.langchain.com/oss/python/langchain/models#tool-calling
5. Middleware: https://docs.langchain.com/oss/python/langchain/middleware
6. LangGraph persistence: https://docs.langchain.com/oss/python/langgraph/persistence
7. OpenAI integration: https://docs.langchain.com/oss/python/integrations/chat/openai
8. Groq integration: https://docs.langchain.com/oss/python/integrations/chat/groq
9. LangSmith tracing: https://docs.langchain.com/langsmith/trace-with-langchain

Reading order: agents + tools before class; create_agent + tool calling during lab; persistence + middleware + tracing after class.

API notes: targets LangChain 1.x; uses langchain.agents.create_agent, langchain.tools.tool, Pydantic schemas and langgraph.checkpoint.memory.InMemorySaver. Verify provider model availability and lock exact package versions in your delivery environment.
