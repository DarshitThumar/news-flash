from __future__ import annotations

from typing import Any, Callable, TypedDict

from langgraph.graph import END, START, StateGraph

from newsflash.models import Article


class NewsState(TypedDict, total=False):
    query: str
    articles: list[Article]
    analysis: Any
    summary: Any
    summarize: bool


def build_workflow(
    fetch_articles: Callable[[str], list[Article]],
    analyze_articles: Callable[[list[Article]], Any],
    summarize_articles: Callable[[list[Article]], Any],
):
    graph = StateGraph(NewsState)
    graph.add_node("fetch", lambda state: {"articles": fetch_articles(state.get("query", ""))})
    graph.add_node(
        "analyze",
        lambda state: {"analysis": analyze_articles(state.get("articles", []))},
    )
    graph.add_node(
        "summarize",
        lambda state: {"summary": summarize_articles(state.get("articles", []))},
    )
    graph.add_edge(START, "fetch")
    graph.add_conditional_edges(
        "fetch",
        lambda state: "analyze" if state.get("articles") else END,
        {"analyze": "analyze", END: END},
    )
    graph.add_conditional_edges(
        "analyze",
        lambda state: "summarize" if state.get("summarize") else END,
        {"summarize": "summarize", END: END},
    )
    graph.add_edge("summarize", END)
    return graph.compile()
