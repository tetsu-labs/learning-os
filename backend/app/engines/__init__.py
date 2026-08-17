from collections import defaultdict
from ..models import WeaknessScore, PatternResult, ReviewItem

class WeaknessEngine:
    def analyze(self,bundle,target_type="knowledgeNode"):
        qmap={q.id:q for q in bundle.questions}; stats=defaultdict(lambda:{"n":0,"e":0,"c":0.0,"t":0.0}); elapsed=sorted([l.elapsed_ms for l in bundle.answer_logs if l.elapsed_ms and l.elapsed_ms>0]); med=elapsed[len(elapsed)//2] if elapsed else 0
        for log in bundle.answer_logs:
            q=qmap.get(log.question_id)
            if not q: continue
            targets=q.domain_ids if target_type=="domain" else q.keyword_ids if target_type=="keyword" else q.knowledge_node_ids
            for tid in targets:
                s=stats[tid]; s["n"]+=1; s["e"]+=int(not log.is_correct)
                if log.confidence is not None: s["c"]+=max(0.0,(3-log.confidence)/2)
                if med and log.elapsed_ms: s["t"]+=min(1.0,max(0.0,(log.elapsed_ms/med-1)/2))
        out=[]
        for tid,s in stats.items():
            n=s["n"]; er=s["e"]/n; cp=s["c"]/n; tp=s["t"]/n; evidence=min(1.0,n/5); score=evidence*(.7*er+.2*cp+.1*tp)
            out.append(WeaknessScore(target_type=target_type,target_id=tid,attempts=n,errors=s["e"],error_rate=round(er,4),confidence_penalty=round(cp,4),time_penalty=round(tp,4),weakness_score=round(min(1.0,score),4)))
        return sorted(out,key=lambda x:(-x.weakness_score,-x.attempts,x.target_id))

class PatternClassifier:
    RULES={"availability":("高可用","可用性","multi-az","冗長"),"cost":("コスト","安価","費用"),"security":("暗号","セキュリティ","権限","iam","認証","認可"),"performance":("性能","パフォーマンス","レイテンシ","高速"),"scalability":("スケール","拡張","auto scaling","急増"),"migration":("移行","migration","オンプレミス")}
    def classify(self,questions):
        out=[]
        for q in questions:
            text=" ".join([q.stem,q.explanation,*[c.text for c in q.choices]]).lower(); labels=[name for name,terms in self.RULES.items() if any(t.lower() in text for t in terms)]; out.append(PatternResult(question_id=q.id,labels=labels or ["unclassified"]))
        return out

class ReviewScheduler:
    def schedule(self,weaknesses,limit=20):
        items=[ReviewItem(target_id=w.target_id,priority=round(min(1.0,w.weakness_score+min(.15,w.attempts*.02)),4),reason=f"weakness={w.weakness_score:.2f}, errors={w.errors}/{w.attempts}") for w in weaknesses]
        return sorted(items,key=lambda x:(-x.priority,x.target_id))[:limit]
