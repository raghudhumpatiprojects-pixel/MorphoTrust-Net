"""Frozen proposed MorphoTrust-Net v1. Image-derived structure, NOT anatomy.
No data acquisition, held-out loader, fitting, or model checkpoint access at import.
"""
import math
import torch
from torch import nn
import torch.nn.functional as F
from torchvision import models
from torchvision.transforms import functional as TF, InterpolationMode
from PIL import Image
import numpy as np

VARIANTS=('full','visual_only','rgb_twin','ungated','no_alignment')
MEAN=(0.44763608847684383,0.43067931899190487,0.5087993457255428)
STD=(0.28344634296388155,0.2747151642717048,0.3090298768909282)
WEIGHTS=(0.9043367346938775,1.1182965299684542)
AUX_VISUAL=0.25
AUX_STRUCTURE=0.25
ALIGN_WEIGHT=0.05
RESIDUAL_BOUND=2.0
SIZE=224

def prepare_pair(pil,geometry,training=False,generator=None):
    """Paired transforms of RGB and geometric valid-content mask.
    Geometry describes only deterministic Phase02A padding, never anatomy.
    The caller must guard data split and verify the image hash before calling.
    """
    if pil.mode!='RGB' or pil.size!=(SIZE,SIZE):
        raise ValueError('Expected verified RGB 224x224 PNG')
    def integer(k):
        x=float(geometry[k])
        if not math.isfinite(x) or x<0 or int(x)!=x:raise ValueError('Bad geometry '+k)
        return int(x)
    l,t,r,b=[integer(k) for k in ('pad_left','pad_top','pad_right','pad_bottom')]
    w,h=integer('resized_width'),integer('resized_height')
    if w<=0 or h<=0 or l+w+r!=SIZE or t+h+b!=SIZE:raise ValueError('Inconsistent geometry')
    mask=np.zeros((SIZE,SIZE),np.uint8);mask[t:t+h,l:l+w]=255
    mask=Image.fromarray(mask)
    if training:
        # Exact baseline augmentation family; sample once and transform both inputs.
        u=torch.rand(3,generator=generator).tolist()
        if u[0]<.5:pil=TF.hflip(pil);mask=TF.hflip(mask)
        if u[1]<.5:pil=TF.vflip(pil);mask=TF.vflip(mask)
        angle=20*u[2]-10
        pil=TF.rotate(pil,angle,interpolation=InterpolationMode.BILINEAR,fill=0)
        mask=TF.rotate(mask,angle,interpolation=InterpolationMode.NEAREST,fill=0)
    rgb=TF.to_tensor(pil);valid=(TF.to_tensor(mask)>.5).float()
    return rgb,valid

def structural_view(rgb,valid):
    """Fixed bounded luminance, Sobel magnitude, absolute 4-neighbour Laplacian.
    Suppress edge responses when 3x3 support intersects invalid geometric padding.
    Values in [0,1]; no learned segmentation or anatomical interpretation.
    """
    lum=(rgb*rgb.new_tensor([.299,.587,.114]).view(1,3,1,1)).sum(1,keepdim=True)
    gx=rgb.new_tensor([[-1.,0.,1.],[-2.,0.,2.],[-1.,0.,1.]]).reshape(1,1,3,3)/8.
    gy=gx.transpose(-1,-2).contiguous()
    lap=rgb.new_tensor([[0.,1.,0.],[1.,-4.,1.],[0.,1.,0.]]).reshape(1,1,3,3)/4.
    safe=(F.conv2d(valid,torch.ones_like(gx),padding=1)>=8.999).to(rgb.dtype)
    dx=F.conv2d(lum,gx,padding=1);dy=F.conv2d(lum,gy,padding=1)
    grad=((dx*dx+dy*dy+1e-12).sqrt()-1e-6).clamp(0,1)*safe
    detail=F.conv2d(lum,lap,padding=1).abs().clamp(0,1)*safe
    return torch.cat([lum*valid,grad,detail],dim=1)

def js_disagreement(zv,zs):
    """Normalized Jensen-Shannon divergence between two predictive distributions.
    Diagnostic score only, not identified epistemic/aleatoric uncertainty.
    """
    lv=F.log_softmax(zv,dim=1);ls=F.log_softmax(zs,dim=1)
    lm=torch.logaddexp(lv,ls)-math.log(2.)
    d=.5*((lv.exp()*(lv-lm)).sum(1)+(ls.exp()*(ls-lm)).sum(1))/math.log(2.)
    return d.clamp(0,1)

class VisualEncoder(nn.Module):
    def __init__(self,pretrained_state=None):
        super().__init__()
        base=models.efficientnet_b0(weights=None)
        if pretrained_state is not None:
            base.load_state_dict(pretrained_state,strict=True)
        self.features=base.features
        # torchvision B0 stage indices 3,5,8; dimensions checked by smoke tests.
        self.stages=(3,5,8)
        self.project=nn.ModuleList([nn.Sequential(nn.Linear(ch,64),nn.GELU(),nn.LayerNorm(64)) for ch in (40,112,1280)])
    def forward(self,x):
        out=[]
        for i,layer in enumerate(self.features):
            x=layer(x)
            if i in self.stages:
                out.append(self.project[len(out)](F.adaptive_avg_pool2d(x,1).flatten(1)))
        if len(out)!=3:raise RuntimeError('Unexpected B0 architecture')
        return torch.cat(out,dim=1)

class StructureEncoder(nn.Module):
    def __init__(self):
        super().__init__();layers=[];c=3
        for out in (16,32,64,128):
            layers += [nn.Conv2d(c,out,3,stride=2,padding=1,bias=False),nn.BatchNorm2d(out),nn.SiLU()]
            c=out
        self.features=nn.Sequential(*layers)
        self.project=nn.Sequential(nn.Linear(128,64),nn.GELU(),nn.LayerNorm(64))
    def forward(self,x,valid):
        q=self.features(x)
        m=F.interpolate(valid,size=q.shape[-2:],mode='area')
        pooled=(q*m).sum(dim=(2,3))/m.sum(dim=(2,3)).clamp_min(1e-6)
        return self.project(pooled)

class MorphoTrustNet(nn.Module):
    def __init__(self,variant='full',pretrained_state=None):
        super().__init__()
        if variant not in VARIANTS:raise ValueError(variant)
        self.variant=variant
        self.visual=VisualEncoder(pretrained_state)
        self.visual_head=nn.Sequential(nn.Dropout(.2),nn.Linear(192,2))
        self.register_buffer('mean',torch.tensor(MEAN).view(1,3,1,1))
        self.register_buffer('std',torch.tensor(STD).view(1,3,1,1))
        if variant!='visual_only':
            self.structure=StructureEncoder()
            self.structure_head=nn.Sequential(nn.Dropout(.2),nn.Linear(64,2))
            self.correction=nn.Sequential(nn.Linear(256,64),nn.GELU(),nn.Dropout(.2),nn.Linear(64,1))
    def forward(self,rgb,valid):
        if rgb.ndim!=4 or rgb.shape[1:]!=(3,SIZE,SIZE) or valid.shape!=(len(rgb),1,SIZE,SIZE):
            raise ValueError('Expected RGB batch + geometric valid-region mask')
        f=self.visual((rgb-self.mean)/self.std);zv=self.visual_head(f)
        if self.variant=='visual_only':
            return {'logits':zv,'visual_logits':zv,'structure_logits':None,'disagreement':rgb.new_zeros(len(rgb)),
                    'gate':rgb.new_zeros(len(rgb)),'residual':rgb.new_zeros(len(rgb))}
        structural=rgb*valid if self.variant=='rgb_twin' else structural_view(rgb,valid)
        s=self.structure(structural,valid);zs=self.structure_head(s)
        d=js_disagreement(zv,zs)
        g=torch.ones_like(d) if self.variant=='ungated' else (1-d.detach())
        delta=RESIDUAL_BOUND*torch.tanh(self.correction(torch.cat((f,s),dim=1)).squeeze(1))
        visual_margin=zv[:,1]-zv[:,0];correction=g*delta;fused=visual_margin+correction
        logits=torch.stack([-fused/2,fused/2],dim=1)
        return {'logits':logits,'visual_logits':zv,'structure_logits':zs,'disagreement':d,'gate':g,'residual':correction}

def objective(outputs,y,variant):
    """Same fixed class weights as Phase02B; joint supervised auxiliary heads.
    Agreement regularizer is mildly weighted and weighted by detached joint
    correct-class support, not a blanket constraint that forces agreement.
    """
    if variant not in VARIANTS:raise ValueError(variant)
    w=outputs['logits'].new_tensor(WEIGHTS)
    ce=lambda z:F.cross_entropy(z,y,weight=w)
    fused=ce(outputs['logits'])
    if variant=='visual_only':
        return fused,{'fused_ce':fused.detach(),'visual_ce':fused.detach(),'structure_ce':fused.new_zeros(()),'alignment':fused.new_zeros(())}
    v=ce(outputs['visual_logits']);s=ce(outputs['structure_logits'])
    pv=F.softmax(outputs['visual_logits'],dim=1).gather(1,y[:,None]).squeeze(1)
    ps=F.softmax(outputs['structure_logits'],dim=1).gather(1,y[:,None]).squeeze(1)
    support=(pv*ps).detach()
    align=(support*outputs['disagreement']).mean()
    a=0. if variant=='no_alignment' else ALIGN_WEIGHT
    total=fused+AUX_VISUAL*v+AUX_STRUCTURE*s+a*align
    return total,{'fused_ce':fused.detach(),'visual_ce':v.detach(),'structure_ce':s.detach(),'alignment':align.detach()}

def selective_scores(outputs,temperature):
    """Preserve 02C standardized confidence, plus exploratory disagreement score."""
    if not math.isfinite(float(temperature)) or not .05-1e-10<=float(temperature)<=20+1e-10:
        raise ValueError('Invalid temperature')
    margin=outputs['logits'][:,1]-outputs['logits'][:,0]
    p=torch.sigmoid(margin/float(temperature));c=torch.maximum(p,1-p)
    return p,c,c*(1-outputs['disagreement'].clamp(0,1))

