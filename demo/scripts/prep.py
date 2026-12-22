from PIL import Image, ImageDraw
import numpy as np
S='shots/'; O='comp/img/'; BG=(245,237,220)
def c(r): return tuple(int(v*2) for v in r)
for n in ['A0_form','B1_repeat','B2_requests','B3_prev','B4_result','E1_adults','E2_price','T0_batch','T1_table','Ab_about']:
    Image.open(S+n+'.png').convert('RGB').save(O+n+'.jpg', quality=93, subsampling=0)
a1=Image.open(S+'A1_result.png').convert('RGB')
crops={'a_label':(378,1214,760,1238),'a_value':(378,1243,760,1290),'a_prog':(378,1318,760,1336),'a_key':(370,1350,764,1505),
       'a_cap':(378,1508,760,1530),'a_shap':(762,1214,1532,1563),'a_words':(762,1584,1532,1790)}
for k,r in crops.items(): a1.crop(c(r)).save(O+k+'.png')
base=a1.copy(); ImageDraw.Draw(base).rectangle(c((366,1205,1534,1800)), fill=BG); base.save(O+'A1_base.jpg', quality=93, subsampling=0)
a1.save(O+'A1_result.jpg', quality=93, subsampling=0)
e3=Image.open(S+'E3_error.png').convert('RGB')
e3.crop(c((374,1209,1527,1340))).save(O+'e_err.png')
eb=e3.copy(); ImageDraw.Draw(eb).rectangle(c((370,1205,1530,1345)), fill=BG); eb.save(O+'E3_base.jpg', quality=93, subsampling=0)
print('ok')
