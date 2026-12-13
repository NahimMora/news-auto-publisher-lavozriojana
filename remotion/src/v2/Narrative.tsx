import React from "react";
import {z} from "zod";
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, interpolate} from "remotion";
import {V2_FONT_SANS, V2_FONT_SERIF} from "./tokens";

export const narrativeSchema=z.object({
  voice:z.string().min(1), credit:z.string().max(40),
  cues:z.array(z.object({from:z.number().int().nonnegative(),text:z.string().min(1).max(18)})).min(1),
  scenes:z.array(z.object({from:z.number().int().nonnegative(),factId:z.string().min(1),
    kind:z.enum(["agenda","territorio","cultura","paso","estado"]),value:z.string().min(1).max(34)})).min(1)
});

export function FactPanel({value,frame,kind}:{value:string;frame:number;kind:string}){
  const p=interpolate(frame,[0,8],[0,1],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const light=kind==="paso"||kind==="agenda";
  return <div style={{position:"absolute",left:70,top:510,width:810,padding:"42px 44px",
    transform:"translateY("+((1-p)*36)+"px)",backgroundColor:light?"#fff4ce":"#141f32",
    borderLeft:"18px solid "+(light?"#b11129":"#ffc35a"),color:light?"#111b29":"white",
    fontFamily:kind==="estado"?V2_FONT_SERIF:V2_FONT_SANS,fontSize:value.length>19?74:94,lineHeight:1.08,
    overflowWrap:"anywhere",fontWeight:900}}>{value}</div>;
}

type Props=z.infer<typeof narrativeSchema>&{title:string;file:string};
export const Narrative:React.FC<Props>=({title,file,scenes,cues,voice,credit})=>{
  const frame=useCurrentFrame();
  const current=scenes.filter(x=>x.from<=frame).slice(-1)[0]||scenes[0];
  const i=scenes.indexOf(current);
  const word=Math.max(0,cues.filter(x=>x.from<=frame).length-1);
  const group=cues.slice(Math.floor(word/3)*3,Math.floor(word/3)*3+3);
  const culture=scenes[0].kind==="cultura";
  const accent=culture?"#ffbeda":"#ffce61";
  return <AbsoluteFill style={{backgroundColor:culture?"#381533":"#101e31",color:"white",fontFamily:V2_FONT_SANS}}>
    <Audio src={staticFile(voice)}/>
    {file&&i===0?<Img src={staticFile(file)} style={{position:"absolute",top:380,left:75,width:815,height:665,
      objectFit:"cover",borderRadius:culture?340:0}}/>:null}
    <div style={{position:"absolute",top:236,left:70,fontSize:46,fontWeight:900}}>LA VOZ RIOJANA</div>
    <div style={{position:"absolute",top:316,left:70,width:816,display:"flex",gap:12}}>
      {scenes.map((s,k)=><div key={s.from} style={{height:9,flex:1,background:k<=i?accent:"#746779"}}/>)}
    </div>
    {i===0?<div style={{position:"absolute",top:880,left:70,width:816,padding:30,fontSize:86,
      background:"#101e31",lineHeight:1.02,fontWeight:900,fontFamily:culture?V2_FONT_SERIF:V2_FONT_SANS}}>{title}</div>:
      <><div style={{position:"absolute",top:387,left:70,fontSize:48,color:accent,fontWeight:800}}>{title}</div>
        <FactPanel frame={frame-current.from} value={current.value} kind={current.kind}/>
        <div style={{position:"absolute",left:70,top:927,fontSize:169,fontWeight:900,color:accent}}>0{i+1}</div></>}
    <div style={{position:"absolute",left:70,top:1230,fontSize:30,color:accent}}>{credit}</div>
    <div style={{position:"absolute",top:1320,left:70,width:820,fontSize:group.map(c=>c.text).join(" ").length>22?43:56,
      display:"flex",gap:16,flexWrap:"wrap",fontWeight:850}}>
      {group.map(c=><span key={c.from} style={{color:c===cues[word]?accent:"white",opacity:frame>=c.from?1:0,
        transform:c===cues[word]?"translateY(-6px)":"none"}}>{c.text}</span>)}
    </div>
  </AbsoluteFill>;
};
