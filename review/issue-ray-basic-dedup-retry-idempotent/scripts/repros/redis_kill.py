"""Exact dedup on Ray: kill ONE worker after its batch claimed keys, let Ray retry the task."""
import os,sys,signal,json,logging,warnings,glob
warnings.filterwarnings("ignore")
import pyarrow as pa, ray
from loguru import logger; logger.remove()
import data_juicer
from data_juicer.core.data.ray_dataset import RayDataset
from data_juicer.ops.deduplicator.ray_document_deduplicator import RayDocumentDeduplicator
mode=sys.argv[1]; FLAG="/tmp/dedup_kill"; [os.remove(f) for f in glob.glob(FLAG+"*")]
class Faulty(RayDocumentDeduplicator):
    def compute_stats_batched(self,samples,context=False):
        out=super().compute_stats_batched(samples,context)
        if mode=="kill" and 5000 in samples["id"]:
            try: fd=os.open(FLAG,os.O_CREAT|os.O_EXCL)
            except FileExistsError: return out
            os.kill(os.getpid(),signal.SIGKILL)       # node loss / OOM-killer after the claim, before the block is stored
        return out
ray.init(num_cpus=2,include_dashboard=False,log_to_driver=False,object_store_memory=500_000_000,logging_level="ERROR")
ray.data.DataContext.get_current().enable_progress_bars=False
N=20000; COP=2
blocks=[pa.table({"id":list(range(b*1000,(b+1)*1000)),"text":[f"doc {(b*1000+i)%(N//COP)}" for i in range(1000)]}) for b in range(N//1000)]
op=Faulty(num_proc=2,dedup_set_num=2,backend="redis",redis_address="redis://127.0.0.1:6379/15")
ds=RayDataset(ray.data.from_arrow(blocks),auto_op_parallelism=False).process([op])
rows=ds.data.take_all(); uniq=len({r["text"] for r in rows})
print(json.dumps(dict(tree=data_juicer.__file__.split("/")[-3],mode=mode,rows_in=N,distinct_expected=N//COP,rows_kept=len(rows),distinct_kept=uniq,docs_lost=N//COP-uniq,dups_kept=len(rows)-uniq,killed=os.path.exists(FLAG))))
