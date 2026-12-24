"""Parquet w/ fixed_size_list<float32> embeddings -> one text mapper on Ray -> Lance -> vector index."""
import os,sys,shutil,json,logging
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, ray, lance
from loguru import logger; logger.remove()
import data_juicer
os.makedirs("/tmp/lv/in",exist_ok=True); shutil.rmtree("/tmp/lv/out.lance",ignore_errors=True)
n=2000; rng=np.random.default_rng(0)
for i in range(2):
    pq.write_table(pa.table({"text":["a  b"]*n,"emb":pa.FixedSizeListArray.from_arrays(pa.array(rng.random(n*64,dtype=np.float32)),64)}),f"/tmp/lv/in/{i}.parquet")
ray.init(num_cpus=2,include_dashboard=False,log_to_driver=False,object_store_memory=500_000_000,logging_level="ERROR")
from data_juicer.core.data.ray_dataset import RayDataset
from data_juicer.core.ray_exporter import RayExporter
from data_juicer.ops.mapper.whitespace_normalization_mapper import WhitespaceNormalizationMapper as WS
ds=RayDataset(ray.data.read_parquet("/tmp/lv/in"),auto_op_parallelism=False).process([WS(num_proc=2)])
res=dict(tree=data_juicer.__file__.split("/")[-3])
shutil.rmtree("/tmp/lv/out.lance",ignore_errors=True)
lance.write_dataset(pa.concat_tables(ray.get(ds.data.to_arrow_refs())),"/tmp/lv/out.lance")
d=lance.dataset("/tmp/lv/out.lance"); res["emb_type"]=str(d.schema.field("emb").type); res["bytes_mib"]=round(sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk("/tmp/lv/out.lance") for f in fs)/2**20,2)
try:
    d.create_index("emb","IVF_FLAT",num_partitions=2,metric="cosine"); res["index"]="ok"
except Exception as e: res["index"]="%s: %s"%(type(e).__name__,str(e)[:200])
print(json.dumps(res))
