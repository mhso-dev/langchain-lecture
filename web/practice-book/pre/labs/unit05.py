"""실제 LangGraph 정적 중단/교차 재개. 외부 발행은 수행하지 않는다."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
class Episode(TypedDict, total=False):
    title: str
    minutes: int
    draft: str
    checked: bool
    status: str

def draft(state):
    from labs.live import generate
    script=generate('unit05', f"팟캐스트 {state['title']}의 {state['minutes']}분 진행용 대본 개요를 한국어로 작성하세요. 도입/대화/마무리 시간과 진행자 멘트 한 줄씩, 총 250자 이내.")
    return {'draft':script,'checked':False,'status':'검수 대기'}

def publish(state):
    return {'status':'발행 준비 완료' if state.get('checked') else '보류'}

def make_graph():
    builder=StateGraph(Episode)
    builder.add_node('draft',draft); builder.add_node('publish',publish)
    builder.add_edge(START,'draft'); builder.add_edge('draft','publish'); builder.add_edge('publish',END)
    return builder.compile(checkpointer=InMemorySaver(),interrupt_before=['publish'])

def config(thread_id): return {'configurable':{'thread_id':thread_id}}

def start(graph,thread_id,title,minutes):
    if graph.get_state(config(thread_id)).values:
        raise ValueError('이미 존재하는 스레드입니다. 재개하거나 다른 이름을 쓰세요.')
    graph.invoke({'title':title,'minutes':minutes},config(thread_id))
    return graph.get_state(config(thread_id))

def resume(graph,thread_id,approved):
    snapshot=graph.get_state(config(thread_id))
    if snapshot.next != ('publish',):
        raise ValueError('재개할 검수 대기 단계가 없습니다.')
    graph.update_state(config(thread_id),{'checked':approved})
    return graph.invoke(None,config(thread_id))
