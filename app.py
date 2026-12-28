"""Streamlit interface for the Financial Document RAG Assistant."""
import json,os
from pathlib import Path
import streamlit as st,pandas as pd,plotly.express as px
import fitz
from rag import RAG,Session,BASE,DATA,OUT,LOG,UNKNOWN,TYPE
st.set_page_config(page_title="Financial Document RAG Assistant",page_icon="📑",layout="wide")
st.markdown('''<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
[data-testid="stSidebar"] {background:#edf4f6;}
[data-testid="stMetric"] {border:1px solid #dce7e9; border-radius:9px; padding:12px 14px;background:#f6fafb;}
h1,h2,h3 {color:#14394c;}
[data-testid="stChatMessage"] {border:1px solid #dce7e9; border-radius:12px;}
</style>''',unsafe_allow_html=True)
@st.cache_resource
def engine(mode):return RAG(mode)
def safe_read(p):
 return pd.read_csv(p).fillna('') if p.exists() else pd.DataFrame()
with st.sidebar:
 st.title("Financial RAG")
 st.caption("GENAI-AGENT-005")
 role=st.selectbox("Role (demo)",["Analyst","Admin"])
 mode=st.radio("Answer mode",["Offline evidence","OpenAI (API key required)"])
 dtype=st.selectbox("Document filter",["All documents",*TYPE.values()])
 if st.button("Clear conversation",use_container_width=True):
  st.session_state.pop('conversation',None);st.session_state.pop('session',None)
 st.divider();st.caption("Synthetic educational corpus. Role selector demonstrates view scope; it is not authentication.")
 st.caption("MMR: k=5 | fetch_k=15\n\nChunk size 1000 | overlap 200")
st.title("Financial Document RAG Assistant")
st.warning("AI outputs are for informational purposes only and must be verified against the original document.")
try:rag=engine('openai' if mode.startswith('OpenAI') else 'offline')
except Exception as e:
 st.error(str(e));st.info("Select Offline evidence in the sidebar to continue without an API key.");st.stop()
st.caption(rag.notice)
if 'conversation' not in st.session_state:st.session_state.conversation=[]
if 'session' not in st.session_state:st.session_state.session=Session()
chat,browser,analytics,about=st.tabs(["Ask documents","Document browser","Search analytics","Evaluation"])
def render_reply(r):
 if r['answer']==UNKNOWN:st.warning("I_DONT_KNOW — "+r['reason'])
 else:st.write(r['answer'])
 with st.expander("Citations and retrieval details",expanded=True):
  if r['evidence']:
   for e in r['evidence']:
    st.markdown(f"**{e['source']} · Page {e['page']} · {e['section']}**")
    st.code(f"Metric: {e['metric']} | Period: {e['period']} | Value: {e['value']}",language=None)
  else:st.caption("No verified source span is available.")
  if r['retrieved']:
   frame=pd.DataFrame(r['retrieved'])[['source','page','section','similarity']]
   st.dataframe(frame,use_container_width=True,hide_index=True)
  st.caption(f"Retrieval: {r['retrieval_ms']:.1f} ms | Mode: {r['mode']} | Generation: {r['llm_status']}")
with chat:
 st.subheader("Ask a financial question")
 st.caption("Use a metric and a period, e.g., Q3 2025 or FY 2025. The assistant returns exact evidence, not investment advice.")
 examples=["What was Q3 2025 revenue?","Compare revenue FY 2025 vs FY 2024","What was FY 2030 revenue?"]
 clicked=None
 cols=st.columns(3)
 for col,example in zip(cols,examples):
  if col.button(example,use_container_width=True):clicked=example
 question=st.chat_input("Ask about a financial document")
 q=clicked or question
 if q:
  r=rag.answer(q,session=st.session_state.session,doc_type=None if dtype=="All documents" else dtype,role=role)
  st.session_state.conversation.append((q,r))
 for q,r in st.session_state.conversation[-5:]:
  with st.chat_message('user'):st.write(q)
  with st.chat_message('assistant'):render_reply(r)
with browser:
 st.subheader("Document browser")
 manifest=pd.read_csv(DATA/'document_manifest.csv')
 st.dataframe(manifest[['source','doc_type','pages']],hide_index=True,use_container_width=True)
 chosen=st.selectbox("Select document",list(TYPE))
 pages=[p for p in rag.pages if p['source']==chosen]
 page=st.selectbox("Page",list(range(1,len(pages)+1)))
 col1,col2=st.columns([1.15,1])
 with col1:
  pdf=fitz.open(DATA/chosen);pix=pdf[page-1].get_pixmap(matrix=fitz.Matrix(1,1));st.image(pix.tobytes('png'),caption=f"{chosen}, page {page}",use_container_width=True);pdf.close()
 with col2:
  p=pages[page-1];st.markdown(f"**Section:** {p['section']}  \n**Document type:** {p['doc_type']}  \n**Total pages:** {len(pages)}")
  st.download_button("Download original PDF",(DATA/chosen).read_bytes(),file_name=chosen,mime="application/pdf")
  st.text_area("Extracted page text",p['text'],height=400,disabled=True)
with analytics:
 st.subheader("Search analytics")
 audit=safe_read(LOG/'audit_log.csv');gen=safe_read(LOG/'genai_log.csv')
 if len(audit)==0:st.info("No query activity yet. Ask a question to populate analytics.")
 else:
  a,b,c,d=st.columns(4)
  ans=int((audit.status=='answered').sum());unans=len(audit)-ans
  a.metric("Logged queries",len(audit));b.metric("Answered",ans);c.metric("Unanswered",unans);d.metric("Median retrieval",f"{audit.loc[audit.retrieval_ms>0,'retrieval_ms'].median():.1f} ms" if (audit.retrieval_ms>0).any() else "n.a.")
  counts={}
  for raw in gen.get('citations',[]):
   for item in json.loads(raw or '[]'):counts[item['source']]=counts.get(item['source'],0)+1
  left,right=st.columns(2)
  with left:
   docs=pd.DataFrame(list(counts.items()),columns=['Document','Citations']).sort_values('Citations',ascending=True)
   st.plotly_chart(px.bar(docs,x='Citations',y='Document',orientation='h',title='Top cited documents',color_discrete_sequence=['#287e83']),use_container_width=True)
  with right:
   gaps=audit[audit.status=='unanswered'].groupby('query').size().sort_values(ascending=False).head(8).rename('Count').reset_index()
   st.markdown("**Top unanswered questions**");st.dataframe(gaps,hide_index=True,use_container_width=True)
  volume=audit.assign(minute=pd.to_datetime(audit.timestamp,utc=True,format='mixed').dt.floor('min')).groupby('minute').size().rename('Queries').reset_index()
  st.plotly_chart(px.line(volume,x='minute',y='Queries',markers=True,title='Query volume by UTC minute',color_discrete_sequence=['#255f77']),use_container_width=True)
  st.caption("Includes executed evaluation queries and any live demonstration questions.")
  if role=='Admin':st.download_button('Download audit log',(LOG/'audit_log.csv').read_bytes(),file_name='audit_log.csv',mime='text/csv',key='audit')
with about:
 st.subheader("Executed evaluation")
 mp=OUT/'metrics.json'
 if mp.exists():
  m=json.loads(mp.read_text());c1,c2,c3,c4=st.columns(4)
  c1.metric("Grounded accuracy",f"{m['grounded_accuracy']:.1%}");c2.metric("Citation correctness",f"{m['citation_correctness']:.1%}");c3.metric("Hallucinated figures",m['false_financial_figures']);c4.metric("Test queries",m['total_queries'])
  st.caption("Measured offline on synthetic PDFs; OpenAI API path requires a configured key and independent validation.")
  st.image(str(OUT/'accuracy_comparison.png'),width=600)
  st.dataframe(pd.read_csv(OUT/'evaluation_results.csv')[['id','category','question','actual_answer','grounded_correct','citation_correct']],hide_index=True,use_container_width=True)
 else:st.info('Run python evaluate.py to generate the evaluation.')
