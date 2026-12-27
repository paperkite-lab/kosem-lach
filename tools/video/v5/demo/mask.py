from huggingface_hub import hf_hub_download as h
import onnxruntime as o,cv2,numpy as np
o.set_default_logger_severity(3); im=cv2.imread('o/k.png'); so=o.SessionOptions(); so.enable_cpu_mem_arena=False
s=o.InferenceSession(h('tomjackson2023/rembg','isnet-general-use.onnx'),so); i=s.get_inputs()[0]
g=im[:,300:1800]; g=cv2.LUT(g,np.uint8(255*(np.arange(256)/255)**.6)); x=cv2.resize(g,(1024,1024))[:,:,::-1]/255.-.5
y=s.run(None,{i.name:x.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze(); y=(y-y.min())/(y.max()-y.min())
m=np.zeros((868,1920),np.uint8); m[:,300:1800]=cv2.resize((y*255).astype(np.uint8),(1500,868)); cv2.imwrite('o/k_mask.png',m)
b=cv2.LUT(im,np.uint8(255*(np.arange(256)/255)**.6)); a=m[...,None]/255.; cv2.imwrite('o/k_chk.jpg',cv2.resize(np.hstack([b,(b*a+np.array([60,160,60])*(1-a)).astype(np.uint8)]),(1920,434)))
