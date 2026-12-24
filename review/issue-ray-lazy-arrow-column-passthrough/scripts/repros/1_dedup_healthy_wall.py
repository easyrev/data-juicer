import sys,time,json,logging; import pyarrow as pa, ray
from loguru import logger; logger.remove()
import data_juicer
from data_juicer.core.data.ray_dataset import RayDataset
from data_juicer.ops.deduplicator.ray_document_deduplicator import RayDocumentDeduplicator
ray.init(num_cpus=2,include_dashboard=False,log_to_driver=False,object_store_memory=600_000_000,logging_level="ERROR"); ray.data.DataContext.get_current().enable_progress_bars=False
N=400_000
src=ray.data.from_arrow([pa.table({"id":range(b,b+10000),"text":[f"doc {i%(N//4)}" for i in range(b,b+10000)]}) for b in range(0,N,10000)]).materialize()
def go():
    t=time.perf_counter(); d=RayDataset(src,auto_op_parallelism=False).process([RayDocumentDeduplicator(num_proc=2,dedup_set_num=2)]).data.materialize(); return time.perf_counter()-t,d.count()
go(); r=[go() for _ in range(5)]
print(json.dumps(dict(tree=data_juicer.__file__.split("/")[-3],rows=N,median_s=round(sorted(x for x,_ in r)[2],2),all=[round(x,2) for x,_ in r],kept={c for _,c in r}.pop())))
