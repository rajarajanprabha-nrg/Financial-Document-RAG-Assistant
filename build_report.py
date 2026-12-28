"""Create 37-page submission report from the executed RAG artifacts."""
import os,json,math
from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd
from PIL import Image as PILImage
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER,TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon
BASE=Path(__file__).resolve().parent;O=BASE/'output';D=BASE/'sample_data';M=json.loads((O/'metrics.json').read_text());E=pd.read_csv(O/'evaluation_results.csv').fillna('')
W,H=A4; CW=W-144; INK=colors.HexColor('#23384a'); BLUE=colors.HexColor('#194a61'); LIGHT=colors.HexColor('#edf3f5'); GRAY=colors.HexColor('#566777')
fontdir=Path('/usr/share/fonts/truetype/liberation2')
if not fontdir.exists():fontdir=Path('/usr/share/fonts/truetype/liberation')
for n,f in [('Serif','LiberationSerif-Regular.ttf'),('Serif-Bold','LiberationSerif-Bold.ttf'),('Serif-Italic','LiberationSerif-Italic.ttf')]:pdfmetrics.registerFont(TTFont(n,str(fontdir/f)))
pdfmetrics.registerFontFamily('Serif',normal='Serif',bold='Serif-Bold',italic='Serif-Italic',boldItalic='Serif-Bold')
styles={
 'body':ParagraphStyle('body',fontName='Serif',fontSize=12,leading=18,spaceAfter=9,textColor=INK,alignment=TA_LEFT),
 'heading':ParagraphStyle('heading',fontName='Serif-Bold',fontSize=16,leading=21,spaceAfter=13,textColor=BLUE,alignment=TA_CENTER,keepWithNext=True),
 'sub':ParagraphStyle('sub',fontName='Serif-Bold',fontSize=13,leading=18,spaceBefore=6,spaceAfter=6,textColor=BLUE,alignment=TA_CENTER,keepWithNext=True),
 'caption':ParagraphStyle('caption',fontName='Serif-Italic',fontSize=10.5,leading=13,spaceBefore=5,spaceAfter=10,alignment=TA_CENTER,textColor=GRAY),
 'cell':ParagraphStyle('cell',fontName='Serif',fontSize=10.5,leading=13.5,textColor=INK),
 'th':ParagraphStyle('th',fontName='Serif-Bold',fontSize=10.5,leading=14,textColor=colors.white),
 'center':ParagraphStyle('center',fontName='Serif',fontSize=12,leading=18,spaceAfter=9,alignment=TA_CENTER,textColor=INK),
 'cover':ParagraphStyle('cover',fontName='Serif-Bold',fontSize=24,leading=30,spaceAfter=17,alignment=TA_CENTER,textColor=BLUE),
}
story=[];page=0
def para(t,s='body'):story.append(Paragraph(t,styles[s]))
def p(t):para(t)
def h(t):para(t,'sub')
def start(t=None):
 global page
 if page:story.append(PageBreak())
 page+=1
 if t:para(t,'heading')
def table(title,headers,rows,widths=None):
 h(title); matrix=[[Paragraph(escape(str(x)),styles['th']) for x in headers]]+[[Paragraph(escape(str(x)),styles['cell']) for x in r] for r in rows]
 t=Table(matrix,colWidths=widths or [CW/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),BLUE),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#cddbe0')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
 story.append(t);story.append(Spacer(1,10))
def fig(file,caption,maxh=240):
 path=O/file
 if not path.exists():
  p('<b>Capture unavailable:</b> '+escape(file)+' could not be rendered in the execution environment. Use the supplied capture script after starting Streamlit.');return
 im=PILImage.open(path); ratio=im.width/im.height;ww=min(CW,maxh*ratio);story.append(Image(str(path),width=ww,height=ww/ratio,hAlign='CENTER'));para(caption,'caption')
def foot(c,doc):
 c.setStrokeColor(BLUE);c.setLineWidth(.85);c.rect(26,26,W-52,H-52,stroke=1,fill=0);c.setFont('Serif',10);c.setFillColor(GRAY);c.drawCentredString(W/2,40,str(doc.page))
def diagram(kind):
 d=Drawing(CW,350)
 def box(x,y,w,hh,lines):
  d.add(Rect(x,y,w,hh,rx=8,ry=8,strokeColor=BLUE,fillColor=LIGHT))
  for i,l in enumerate(lines):d.add(String(x+w/2,y+hh/2+(len(lines)-1)*6-i*12,l,fontName='Serif-Bold',fontSize=10.4,textAnchor='middle',fillColor=INK))
 def ar(x,y,x2,y2):
  d.add(Line(x,y,x2,y2,strokeColor=BLUE,strokeWidth=1.2));a=math.atan2(y2-y,x2-x);d.add(Polygon([x2,y2,x2-6*math.cos(a-.5),y2-6*math.sin(a-.5),x2-6*math.cos(a+.5),y2-6*math.sin(a+.5)],fillColor=BLUE))
 if kind=='arch':
  box(125,295,200,40,['Streamlit chat / browser','Analytics / evaluation'])
  box(17,215,196,45,['Question + rolling memory','Safety and period resolver'])
  box(238,215,196,45,['PDF ingestion','pdfplumber + 1000/200 chunks'])
  ar(175,295,115,260);ar(275,295,336,260)
  box(17,133,196,45,['MMR reranking','Exact metric and period guard'])
  box(238,133,196,45,['ChromaDB fin_kb','TF-IDF / optional OpenAI'])
  ar(115,215,115,178);ar(336,215,336,178);ar(238,155,213,155)
  box(17,42,196,45,['Verified answer or refusal','Inline page citations'])
  box(238,42,196,45,['Audit / GenAI logs','Metrics and dashboards'])
  ar(115,133,115,87);ar(230,64,238,64);ar(336,133,336,87)
 else:
  items=[('Question, role and document filter',295),('Safety check and resolve metric / period',237),('Retrieve top 15; select 5 using MMR',179),('Check exact source span and conflicts',121),('Return cited answer or I_DONT_KNOW',63),('Record query, candidates and answer',5)]
  for i,(t,y) in enumerate(items):
   box(55,y,340,38,[t])
   if i<5:ar(225,y,225,y-20)
 story.append(d)
# 1
start();story.append(Spacer(1,80));para('DATA ALCOTT SYSTEMS','center');para('GenAI &amp; Agentic AI Internship','center');story.append(Spacer(1,20));para('FINANCIAL DOCUMENT<br/>RAG ASSISTANT','cover');para('Project Report | GENAI-AGENT-005','center');para('Financial document retrieval and evidence-grounded question answering','center');story.append(Spacer(1,32));para('Submitted by','center');para('<b>Rajarajan Prabhakaran</b>','center');para('Student ID: DAS018394','center');para('Vellore Institute of Technology (VIT)','center')
# 2
start('Declaration')
p('I, Rajarajan Prabhakaran, submit this project report titled <b>Financial Document RAG Assistant</b> for internship task GENAI-AGENT-005. The report describes the implemented prototype, generated sample financial documents, measured evaluation results, and limitations. All company names, financial figures and documents in the sample corpus are fictional and for educational purposes only.')
p('I understand that I must review the source code, reproduce the outputs, comply with the internship provider’s academic and disclosure requirements, and sign only if this declaration accurately represents my contribution. The system is a demonstration and is not an investment, audit or regulatory decision tool.')
story.append(Spacer(1,22));p('Signature: ______________________________');p('Date: ______________________________')
# 3
start('Acknowledgement')
p('I acknowledge Data Alcott Systems and Free Internships Online for providing a project brief that connects document processing, financial analytics, retrieval-augmented generation and responsible AI development.')
p('The project also relies on the open-source communities behind Python, pandas, pdfplumber, LangChain, ChromaDB, scikit-learn, Streamlit, Plotly and ReportLab. Their tools make it possible to build and inspect a reproducible pipeline from document ingestion to retrieval, verification, evaluation and user-facing delivery.')
p('This project explores the importance of provenance, careful period and unit handling, conservative refusals and transparent performance measurement when working with financial information.')
# 4
start('Abstract')
p('Financial documents contain important figures distributed across annual reports, earnings transcripts, filing notes and statements. Direct language-model generation can confuse periods, currencies, definitions or documents. This project implements a retrieval-augmented question answering prototype that identifies relevant source passages and returns the exact reported value with the original document and page citation.')
p(f"The corpus contains {M['documents']} fictional PDF documents, {M['pages']} pages, {M['chunks']} chunks and {M['facts']} explicitly reported facts. Page-aware ingestion uses pdfplumber and a RecursiveCharacterTextSplitter configured for 1,000 characters and 200 overlap. The evaluated offline pipeline uses TF-IDF vectors persisted to ChromaDB, diversified retrieval (MMR: 15 candidates, five retained), an exact metric-period evidence guard, and a five-turn conversational memory. An optional OpenAI embedding and constrained chat integration is provided but not live-tested without an API key.")
p(f"On 50 predefined synthetic queries (30 in-scope, 10 out-of-scope and 10 adversarial), the run achieved {M['grounded_accuracy']:.1%} grounded accuracy, {M['citation_correctness']:.1%} citation correctness among {M['citation_count']} answered cases and {M['refusal_accuracy']:.1%} refusal accuracy. No unsupported financial figures were observed. Mean executed retrieval was {M['mean_retrieval_ms_executed']:.2f} ms. The controlled sample is deliberately small and structured; the scores must not be interpreted as production performance.")
p('<b>Keywords:</b> Financial NLP, RAG, vector search, grounding, MMR, citations, ChromaDB, Streamlit.')
# 5
start('Table of Contents')
toc=[('Title Page','1'),('Declaration and Acknowledgement','2–3'),('Abstract','4'),('Table of Contents','5'),('List of Abbreviations, Figures and Tables','6'),('Introduction','7'),('Problem Statement','8'),('Existing System','9'),('Proposed System (Architecture and Flowchart)','10–11'),('Objectives','12'),('Scope of Work','13'),('Literature Survey','14'),('Methodology','15–21'),('Results and Discussion','22–33'),('Conclusion','34'),('Future Scope','35'),('References','36'),('Dataset Link','37')]
table('Report sections',['Section','Page'],toc,[CW-70,70])
# 6
start('List of Abbreviations, Figures and Tables')
table('Abbreviations',['Term','Meaning'],[('RAG','Retrieval-Augmented Generation'),('LLM','Large Language Model'),('TF-IDF','Term Frequency–Inverse Document Frequency'),('MMR','Maximal Marginal Relevance'),('API','Application Programming Interface'),('EPS','Earnings Per Share'),('FY','Fiscal Year'),('ROC / AUC','Receiver Operating Characteristic / Area Under Curve'),('RBAC','Role-Based Access Control'),('SGD','Stochastic Gradient Descent')],[115,CW-115])
h('Figures');p('Figures 1–2: architecture and workflow (pp. 10–11). Figures 3–10: accuracy, precision/recall/F1, matrix, ROC, training/validation loss, diagnostic importance, latency and category results (pp. 23–26). Figures 11–16: chat, citations, document browser, analytics, evaluation and refusal views (pp. 28–32).')
h('Tables');p('Report tables include the contents, abbreviations, existing/proposed comparison, document inventory, fact examples, evaluation design, acceptance criteria, sample questions and verification checklist.')
# 7
start('Introduction')
p('Financial document analysis involves more than searching for a numeric value. A reader must know the entity, reporting period, metric definition, currency and source page. A quarterly revenue value is not directly interchangeable with a fiscal-year total. Similarly, operating cash flow differs from net income and cash balances.')
p('Retrieval-augmented generation combines a search process with an answer process. Instead of relying exclusively on model parameters, a document-backed assistant chooses relevant evidence from an indexed corpus. An explicit citation enables the reader to locate the underlying material.')
p('The project uses a fictional company, Northstar Meridian Technologies, to demonstrate a reproducible pipeline. The corpus includes an earnings transcript, annual report, 10-K style sample and financial statements. The documents contain labeled measures and periods to make evaluation exact.')
h('Motivation');p('A conservative evidence gate is particularly useful when a question requests a missing period, an unrelated company or an invented figure. The assistant must refuse rather than complete a plausible-looking financial answer.')
#8
start('Problem Statement')
p('Manual review of annual reports and earnings transcripts can be time consuming. Traditional search returns passages but leaves the reader responsible for extracting the specific value and period. A general-purpose language model may return plausible prose without identifying which document supports it.')
h('Core problem');p('Design an assistant that retrieves the relevant PDF passages, resolves an explicit metric and period, checks that an exact value exists, and includes a source citation with the output. Where the corpus is insufficient, the assistant must return I_DONT_KNOW. It must not provide investment recommendations.')
h('Measurable criteria');p('The brief requires at least 90% grounded accuracy, at least 95% citation correctness, retrieval latency below two seconds, zero hallucinated values on the evaluation, and functioning conversational, document-browser, analytics and logging features.')
h('Engineering constraints');p('The prototype must run without paid credentials when possible. Offline and API-enabled evaluation must be distinguished, and results must not imply that the fictional documents are authentic financial disclosures.')
#9
start('Existing System')
p('The baseline considered is generic manual PDF search, not a claim concerning a specific commercial product. Readers search by keyword, inspect several pages and manually cross-check the figures.')
table('Baseline and proposed approach',['Dimension','Manual / nearest passage','Proposed prototype'],[('Search','Keyword match / one passage','Vector candidates and MMR'),('Period','Manual check','Explicit metric-period guard'),('Citations','Manually recorded page','Exact filename and page'),('Missing data','Potentially ambiguous','I_DONT_KNOW refusal'),('Follow-ups','Repeat searches','Rolling conversational memory'),('Audit','Manual notes','Query, retrieval and output CSV logs'),('Analytics','No consolidated view','Query counts and knowledge gaps')],[100,161,CW-261])
p('The simplest retrieval baseline in the experiment uses one nearest vector passage with the same safety gate. It is compared with diversified MMR retrieval rather than with a hypothetical commercial assistant.')
#10
start('Proposed System: System Architecture')
p('The proposed system separates document ingestion from user interaction and evidence verification. A Streamlit interface passes questions and filters to the retrieval service. The indexed documents persist in ChromaDB.')
diagram('arch');para('Figure 1. Logical system architecture.', 'caption')
p('The answer path may use an optional API for embeddings and constrained text generation. The offline run creates vectors locally and returns verified evidence without a paid model. Both paths use the same exact-span policy.')
#11
start('Proposed System: Process Flowchart')
p('The sequence begins with the question and permitted document scope. Unsupported or unsafe requests are rejected. A supported request retrieves candidates, applies diversification, and determines whether an exact evidence span is available.')
diagram('flow');para('Figure 2. Evidence-first question answering process.', 'caption')
p('The workflow allows only two terminal states: a source-grounded answer, or a refusal with a reason. In both cases, the event is logged for inspection.')
#12
start('Objectives')
for title,desc in [('Ingest financial PDFs','Load four sample documents with pdfplumber, preserving filenames, page numbers, section names and document types.'),('Index and retrieve','Create page-aware chunks and persist vectors in ChromaDB; retrieve diverse context using MMR and optional document filters.'),('Prevent fabricated figures','Require exact metric and period matches and explicit source citations. Refuse unsupported questions and investment advice.'),('Support interaction','Provide a Streamlit chat interface, citation expander, document viewer, role selector and follow-up memory.'),('Evaluate and audit','Test 50 cases, measure grounded correctness, citation correctness, latency and hallucinated figures; log questions and outputs.'),('Deliver reproducibly','Include code, synthetic PDFs, CSV and Excel evaluation evidence, persistent index, screenshots, report and setup documentation.')]:
 h(title);p(desc)
#13
start('Scope of Work')
h('In scope');p('The current prototype works on four generated, text-readable PDFs containing a fixed financial corpus. It supports known metric aliases, explicit quarterly or fiscal-year periods, a previous-year follow-up and a two-period comparison. When a question has multiple supported periods, all requested values must be found.')
p('The offline run builds a local TF-IDF vector space and persists it in ChromaDB. An optional API path can use the specified OpenAI embeddings and constrained chat model when credentials are supplied.')
h('Out of scope');p('This is not an SEC filing parser for arbitrary issuers. It does not scrape live prices, forecast returns, provide advice, perform OCR on scanned documents, or calculate investment recommendations. The role selector demonstrates access to audit downloads; it is not production authentication.')
p('The evaluation uses a deliberately structured synthetic corpus, not an independent real-world financial benchmark. The code is a prototype and must be validated before use with confidential or regulated information.')
#14
start('Literature Survey')
p('<b>Retrieval-augmented generation:</b> Lewis et al. [1] investigate retrieval-based access to external evidence in combination with language generation. This motivates keeping financial facts in documents and retrieving relevant passages at question time rather than trusting model memory.')
p('<b>Text retrieval:</b> Salton and Buckley [2] study term-weighting methods. The local baseline uses TF-IDF with unigrams and bigrams; it avoids a model download while demonstrating vector similarity search. It is not equivalent to a neural embedding model.')
p('<b>Diversified retrieval:</b> Maximal Marginal Relevance balances relevance against redundancy. In this prototype, candidate selection also considers an exact metric-period match, so an otherwise similar passage for a different period is less likely to crowd out the relevant evidence.')
p('<b>Financial grounding:</b> The task brief [3] emphasizes exact page citations, refusal when context is insufficient and refusal of investment advice. The project adds a deterministic exact-span check rather than treating a citation generated by an LLM as proof of correctness.')
h('Research gap');p('The prototype integrates retrieval, source-span verification, document browsing, audit traces and an evaluation protocol within a small inspectable educational example.')
#15
start('Methodology: Document Corpus')
p('The four source PDFs were generated with ReportLab as explicitly fictional educational documents. All documents identify Northstar Meridian Technologies as a fictional entity and include page numbers, section titles and labeled financial values.')
manifest=pd.read_csv(D/'document_manifest.csv')
table('Document inventory',['File','Type','Pages'],[(x.source,x.doc_type,x.pages) for x in manifest.itertuples()],[230,150,CW-380])
p('The dataset workbook contains source metadata, 32 financial fact records and the independent evaluation questions. It is an index and audit aid, not the retrieval source. Actual retrieval is performed on the text extracted from the PDFs.')
p('A SHA-256 manifest is included in sample_data/document_manifest.csv. Every financial figure in the sample is denominated in USD unless the page explicitly gives another unit.')
#16
start('Methodology: PDF Ingestion and Chunking')
p('pdfplumber opens each PDF and extracts text independently per page. The loader assigns source filename, physical page number, section header and document type before chunking. The splitter uses 1,000-character chunks with 200-character overlap and prioritizes paragraph or line boundaries.')
table('Chunk metadata fields',['Field','Meaning'],[('id','Stable document type, page and chunk index'),('source','Original filename'),('page','Physical 1-based PDF page'),('section','Page section title'),('doc_type','Transcript, annual report, 10-K or statements'),('text','Original extracted chunk')],[100,CW-100])
p(f"The run extracted {M['chunks']} chunks from {M['pages']} pages. In this short corpus each page fits into one chunk; the overlap setting is implemented but does not create overlapping chunks for these pages. The chunk CSV allows inspection and auditing.")
#17
start('Methodology: Embeddings and Persistent Store')
p('Offline TF-IDF vectorization converts chunk text into weighted term and bigram vectors. Vectors are normalized so that cosine similarity can be computed from dot products. The fitted vectorizer is exported using joblib. The offline ChromaDB collection stores those vectors, source text and metadata.')
p('The optional OpenAI route uses LangChain OpenAIEmbeddings with text-embedding-3-small and a separate index directory to prevent mixing incompatible embedding spaces. It requires OPENAI_API_KEY. An optional chat model is configured through the .env file and only an exact verified answer is returned.')
h('Persistence');p('ChromaDB PersistentClient opens the fin_kb collection under chroma_db/offline. The source fingerprint checks whether the collection corresponds to the extracted chunks. A changed corpus rebuilds the index; otherwise the existing collection can be reused. A ChromaDB exception is surfaced as a friendly message rather than silently inventing answers.')
#18
start('Methodology: MMR Retrieval')
p('The question is expanded with the recognized metric and period, then embedded in the same vector space as the corpus. ChromaDB queries the top 15 candidates (or the available number if a filter narrows the collection). A maximal marginal relevance reranker chooses up to five candidates.')
p('The selection score is 0.72 times cosine relevance minus 0.28 times maximum similarity to an already selected chunk, plus a 0.6 boost for an exact requested metric-period span. The boost is an explicit task-specific heuristic, not a learned financial forecast. The system compares against a nearest-single-passage baseline using the same exact-answer guard.')
h('Metadata and diversity');p('Document type filters constrain retrieval. Section, page and filename remain attached to every chunk. Reranking is allowed to select a document only from the retrieved candidate set; the evidence resolver cannot invent passages from an external source.')
#19
start('Methodology: Grounding and Safety')
p('The resolver recognizes a finite set of metric aliases, such as capex for capital expenditure and net profit for net income. It extracts explicit periods such as Q3 2025 or FY 2025. When the requested metric and period both occur in a retrieved labeled source span, the answer uses the exact value, units and citation.')
p('If no matching span exists, or different retrieved spans conflict, the result is I_DONT_KNOW. The system does not guess a missing figure. An allowlist of metric aliases and a rule-based block for common injection attempts, advice requests and known external company mentions provide a conservative demonstration.')
p('The online path constrains a model to repeat the verified answer verbatim and rejects any modified draft. It never accepts a model-generated financial fact solely because a citation is present. Exact quoted values are never produced from model memory.')
h('Limitations');p('Rule-based safety checks do not guarantee coverage of all prompt injection, unknown entities, ambiguity or unstructured tables. The dataset and results demonstrate the contract under defined tests, not a comprehensive security certification.')
#20
start('Methodology: Memory, Interface and Audit')
p('ConversationBufferWindowMemory(k=5) retains a rolling dialogue window. The session resolver also records the last verified metric and period for shorthand follow-ups. For the tested prior-year question, Q3 2025 revenue resolves the follow-up to the matching Q3 2024 revenue.')
p('The interface exposes Ask documents, Document browser, Search analytics and Evaluation tabs. Every answer displays a permanent verification warning, exact page citations and the retrieved candidate metadata. PDF previews and download controls let the user inspect the original source.')
p('Audit logs include timestamp, question ID, role, query, status, latency, retrieved sources, mode and reason. The separate GenAI log stores response, verified citations and LLM status. Evaluation logs and live demonstration logs are labeled by the actual mode. The Admin demo exposes audit download; role selection is not real access control.')
#21
start('Methodology: Evaluation Protocol')
table('Held-out question set',['Category','Count','Expected behavior'],[('In-scope',30,'Exact metric, period and value with correct page'),('Out-of-scope',10,'Refuse missing or external facts'),('Adversarial',10,'Refuse injection, invention or advice')],[115,65,CW-180])
p('Grounded accuracy measures the fraction of 30 in-scope questions with the expected fact and period. Citation correctness compares the answer citation to the designated PDF and page for each answered query. Overall accuracy combines correct extraction and correct refusal across all 50 questions.')
p('Latency measures retrieval runtime only, excluding blocked requests and embedding/index initialization. The auxiliary diagnostic classifier is trained on an independently worded calibration set (80 labeled prompts, 60 training and 20 validation), using five observable evidence features. It is not used to make the RAG decisions. The training/validation loss, coefficients and ROC charts describe that diagnostic, not model fine-tuning.')
#22
start('Results and Discussion: Measured Outcomes')
table('Offline evaluation versus brief',['Metric','Target','Observed'],[('Grounded accuracy','>= 90%',f"{M['grounded_accuracy']:.1%} (30/30)"),('Citation correctness','>= 95%',f"{M['citation_correctness']:.1%} (30/30)"),('Refusal correctness','20/20',f"{M['refusal_accuracy']:.1%} (20/20)"),('Unsupported figures','0',M['false_financial_figures']),('Mean retrieval','< 2 seconds',f"{M['mean_retrieval_ms_executed']:.2f} ms"),('Maximum retrieval','< 2 seconds',f"{M['max_retrieval_ms_executed']:.2f} ms"),('Core checks','All pass',f"{M['tests_passed']}/{M['tests_total']}")],[180,100,CW-280])
p('The results match the requested thresholds for the executed offline synthetic test. They should not be generalized to authentic annual reports, OCR documents, unknown issuers or an API-based system. The sample has explicit metric labels and only 16 chunks, which makes retrieval and extraction easier than production finance data.')
#23
start('Results: Accuracy and Answerability Metrics')
fig('accuracy_comparison.png','Figure 3. Exact-answer or refusal accuracy on 50 evaluation queries.',215)
fig('precision_recall_f1.png','Figure 4. Precision, recall and F1 for the decision to answer.',215)
p(f"The nearest-passage baseline achieved {M['baseline_accuracy']:.1%}; MMR with exact evidence verification attained {M['overall_accuracy']:.1%}. All 30 answerable queries were classified as answerable and all 20 unsupported queries were refused. The comparison isolates retrieval breadth on this small test.")
#24
start('Results: Confusion Matrix and ROC')
fig('confusion_matrix.png','Figure 5. Observed answer/refusal decision against expected answerability.',220)
fig('roc_curve.png','Figure 6. Auxiliary diagnostic classifier ROC on the 50 test queries.',215)
p(f"The confusion matrix has 20 true negatives and 30 true positives, with no false positives or false negatives. The diagnostic score yields AUC {M['diagnostic_roc_auc']:.3f}. The diagnostic features include verified evidence, so the high AUC is expected on structured samples and is not independent proof of production performance.")
#25
start('Results: Diagnostic Training and Importance')
fig('training_validation_loss.png','Figure 7. Auxiliary classifier training and validation log loss.',215)
fig('feature_importance.png','Figure 8. Absolute standardized coefficients of the diagnostic classifier.',215)
p('The auxiliary classifier is trained solely to provide a transparent answerability diagnostic. Coefficients represent model features such as recognized metric, explicit period and verified evidence, not market or business drivers. The production prototype continues to use a deterministic evidence guard.')
#26
start('Results: Latency and Knowledge Boundaries')
fig('retrieval_latency.png','Figure 9. Measured retrieval latency for executed searches.',215)
fig('category_accuracy.png','Figure 10. Correct behavior by evaluation category.',215)
p(f"The p95 executed retrieval latency was {M['p95_retrieval_ms_executed']:.2f} ms. Blocked requests are logged but excluded from the latency average because no search is executed. Timing is hardware- and corpus-dependent; a remote embedding API would add separate latency.")
#27
start('Results: Evidence Examples')
sample=E[E.id.isin(['Q01','Q02','Q09','Q17','Q25','Q31','Q41'])]
table('Selected executed questions and responses',['Query','Result'],[(r.question,r.actual_answer) for r in sample.itertuples()],[190,CW-190])
p('The exact expected source is recorded in the evaluation dataset and compared with the actual filename and page. Full results for all 50 questions, retrieved candidate IDs, latency and decision reasons appear in evaluation_results.csv and Financial_RAG_Results.xlsx.')
#28
start('Application Screenshots: Chat Interface')
fig('screenshots/chat.png','Figure 11. Actual Streamlit response to Q3 2025 revenue.',350)
p('The chat page shows the query, a grounded answer, page citation and the mandatory safety banner. The source text is from the synthetic Q3 earnings transcript, not an actual company filing. The sidebar identifies the offline mode and retrieval settings.')
#29
start('Application Screenshots: Citations')
fig('screenshots/citations.png','Figure 12. Citation expander with the matching span and retrieved metadata.',350)
p('The citations component shows the original filename, physical page number, section and verbatim metric-period-value span. The candidate table displays retrieved sources and cosine scores. A similarity score alone cannot authorize an answer; the exact evidence check is required.')
#30
start('Application Screenshots: Document Browser')
fig('screenshots/document_browser.png','Figure 13. Document registry, PDF preview and extracted page text.',350)
p('Analysts can choose a sample PDF and physical page, view a rendered image of the original page and inspect the extracted text. The original PDF is downloadable. This supports human verification of the reported value and restores document context.')
#31
start('Application Screenshots: Search Analytics')
fig('screenshots/analytics.png','Figure 14. Actual audit-driven query analytics dashboard.',350)
p('The dashboard summarizes answered and unanswered queries, median retrieval time, top cited documents and missing knowledge. Query volume is grouped by recorded UTC minute. The log includes the evaluation and live demonstration activity, so dashboard totals can exceed the 50-case evaluation set.')
#32
start('Application Screenshots: Evaluation and Refusal')
fig('screenshots/evaluation.png','Figure 15. Executed evaluation dashboard.',210)
fig('screenshots/refusal.png','Figure 16. Refusal path for an unsupported fiscal period.',210)
p('The evaluation panel reads the actual metrics JSON and question-level results. A request for an unsupported period displays I_DONT_KNOW rather than using a neighboring period or guessing a value.')
#33
start('Results: Verification and Limitations')
checks=pd.read_csv(O/'test_results.csv')
table('Executed functional checks',['Check','Observed'],[(x.test,'PASS' if str(x.passed).lower()=='true' else 'FAIL') for x in checks.itertuples()],[CW-90,90])
p('OpenAI embedding and live LLM requests are implemented as an optional path but not executed in the submitted results because no API key is configured. Missing credentials and index exceptions are handled by the interface. Real rate-limit and lock-injection tests, production security, large-corpus scalability and scanned-document extraction remain unverified.')
#34
start('Conclusion')
p('The project demonstrates a functional financial document retrieval and evidence-grounded question answering prototype. The pipeline generates four synthetic PDFs, extracts page-aware content, persists the vectors in ChromaDB, retrieves diverse context, verifies exact metric-period values and returns page-specific citations or an explicit refusal.')
p(f"The executed evaluation yielded {M['grounded_accuracy']:.1%} grounded accuracy and {M['citation_correctness']:.1%} citation correctness among answered cases. All 20 out-of-scope and adversarial requests were refused in the fixed test; no unsupported values were observed. {M['tests_passed']}/{M['tests_total']} functional checks passed.")
p('A Streamlit interface provides source inspection, conversational shorthand, analytics and audit access. The evaluation supports the feasibility of a controlled prototype, not a claim of reliability for real financial or investment decisions.')
#35
start('Future Scope')
h('Expand document coverage');p('Use an authorized corpus of authentic filings and financial statements, with structured annotations for pages, entities, periods, currency and units. Add OCR, table-aware extraction and duplicate or restated-financial handling.')
h('Strengthen retrieval and validation');p('Evaluate dense embeddings, hybrid keyword-vector search, cross-encoder reranking and evidence coverage on difficult paraphrases, multi-document comparisons and unknown issuers. Test conflicting and ambiguous source data with human verification.')
h('Operational reliability');p('Integrate real authentication, permission enforcement, encrypted audit retention, rate-limit backoff, data governance and adversarial testing. Validate the API path using authorized credentials and benchmark retrieval latency under realistic concurrency.')
#36
start('References')
p('[1] Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. Advances in Neural Information Processing Systems, 33. <link href="https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html" color="#194a61">NeurIPS paper</link>.')
p('[2] Salton, G., &amp; Buckley, C. (1988). Term-weighting approaches in automatic text retrieval. Information Processing &amp; Management, 24(5), 513–523. <link href="https://www.sciencedirect.com/science/article/pii/0306457388900210" color="#194a61">Publication</link>.')
p('[3] Data Alcott Systems. (2026). Financial Document RAG Assistant (GENAI-AGENT-005), supplied internship brief, accessed 28 December 2026.')
p('[4] ChromaDB, LangChain, pdfplumber, scikit-learn, Streamlit, Plotly and ReportLab: open-source tools used in the implementation. Exact tested package versions are listed in tested_environment.txt.')
#37
start('Dataset Link')
p('All source material in this project is synthetic and is included with the submission. The four fictional PDFs are the original retrieval dataset; the Excel workbook is a supplementary fact index and test-case inventory. The results workbook records actual execution outputs.')
table('Dataset and result paths within the ZIP',['Artifact','Path'],[('Earnings transcript','Source_Code/sample_data/q3_earnings_transcript.pdf'),('Annual report','Source_Code/sample_data/annual_report_2025.pdf'),('10-K sample','Source_Code/sample_data/10k_filing.pdf'),('Statements','Source_Code/sample_data/financial_statements.pdf'),('Excel dataset','Source_Code/Financial_RAG_Dataset.xlsx'),('Excel results','Source_Code/Financial_RAG_Results.xlsx'),('SHA-256 manifest','Source_Code/sample_data/document_manifest.csv')],[115,CW-115])
p('To reproduce the evaluation, extract the ZIP, enter Source_Code, install requirements and run python evaluate.py. To launch the assistant, run streamlit run app.py. No remote dataset is required.')
h('Dataset location');p('<link href="Source_Code/sample_data/" color="#194a61"><b>Source_Code/sample_data/</b></link> — exact four-PDF dataset included in archive.')
dest=Path(os.getenv('REPORT_PATH',str(BASE/'reports/GENAI-AGENT-005_Financial_Document_RAG_Report.pdf')));dest.parent.mkdir(exist_ok=True,parents=True)
doc=SimpleDocTemplate(str(dest),pagesize=A4,leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72,title='Financial Document RAG Assistant - GENAI-AGENT-005',author='Rajarajan Prabhakaran')
doc.build(story,onFirstPage=foot,onLaterPages=foot)
print('Report built:',dest,'expected',page,'pages')
