"""Untouched-column cost of one text op on Ray. usage: PYTHONPATH=<tree> python bench_arrow.py {blob|emb} {mapper|filter|row}"""
import os,sys,time,re,json,warnings,logging
warnings.filterwarnings("ignore")
import numpy as np, pyarrow as pa, ray
from loguru import logger
logger.remove()
import data_juicer; tree=os.path.basename(os.path.dirname(os.path.dirname(data_juicer.__file__)))
shape,kind=sys.argv[1:3]
ray.init(num_cpus=2,include_dashboard=False,log_to_driver=False,object_store_memory=2_200_000_000,logging_level="ERROR",_system_config={"automatic_object_spilling_enabled":True})
ctx=ray.data.DataContext.get_current(); ctx.enable_progress_bars=False
ctx.execution_options.preserve_order=True
from data_juicer.core.data.ray_dataset import RayDataset
from data_juicer.ops.mapper.whitespace_normalization_mapper import WhitespaceNormalizationMapper
from data_juicer.ops.filter.text_length_filter import TextLengthFilter
from data_juicer.ops.base_op import Mapper
class RowStrip(Mapper):
    _name="row_strip"
    def process_single(self,s):
        s["text"]=s["text"].strip(); return s
rng=np.random.default_rng(0)
def block(b):
    if shape=="blob":
        n=32; raw=rng.integers(0,256,size=(n,256*1024),dtype=np.uint8)
        extra={"images":[[f"{b}_{i}.jpg"] for i in range(n)],"image_bytes":pa.array([[raw[i].tobytes()] for i in range(n)],type=pa.list_(pa.binary()))}
    else:
        n=1000; extra={"emb":pa.FixedSizeListArray.from_arrays(pa.array(rng.random(n*768,dtype=np.float32)),768)}
    return pa.table({"id":pa.array(range(b*n,(b+1)*n)),"text":[f"doc  {i}" for i in range(n)],**extra})
blocks=[block(b) for b in range(24 if shape=="blob" else 16)]
src=ray.data.from_arrow(blocks).materialize()
op={"mapper":lambda:WhitespaceNormalizationMapper(num_proc=2),"filter":lambda:TextLengthFilter(min_len=1,num_proc=2),"row":lambda:RowStrip(num_proc=2)}[kind]()
in_bytes=src.size_bytes()
warm=RayDataset(ray.data.from_arrow(blocks[0].slice(0,4)),auto_op_parallelism=False).process([op]).data.materialize()
t=time.perf_counter()
out=RayDataset(src,auto_op_parallelism=False).process([op]).data.materialize()
wall=time.perf_counter()-t
st=out.stats(); heap=max(float(x) for x in re.findall(r"Peak heap memory usage \(MiB\): [\d.]+ min, ([\d.]+) max",st)) if "Peak heap" in st else None
udf=sum(float(v)*(1 if u=="s" else 1e-3 if u=="ms" else 1e-6) for v,u in re.findall(r"UDF time: .*?([\d.]+)(us|ms|s) total",st))
col="image_bytes" if shape=="blob" else "emb"
print(json.dumps(dict(tree=tree,shape=shape,op=kind,wall_s=round(wall,2),udf_s=round(udf,2),peak_worker_heap_mib=heap,in_mib=round(in_bytes/2**20,1),out_mib=round(out.size_bytes()/2**20,1),type_in=str(src.schema().base_schema.field(col).type),type_out=str(out.schema().base_schema.field(col).type),rows=out.count())))
