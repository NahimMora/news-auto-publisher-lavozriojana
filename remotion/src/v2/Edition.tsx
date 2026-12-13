import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {z} from "zod";
import {V2_FONT_SANS, V2_FONT_SERIF} from "./tokens";

export const editionSchema=z.object({
  family:z.enum(["agenda","cifra","documento","cultura","registro","territorio"]),
  label:z.string().min(1).max(34), value:z.string().max(45),
  credit:z.string().max(44),
});
const ink="#101e31", paper="#fff7e6", blue="#163fc1", red="#ae1834";
type Props=z.infer<typeof editionSchema>&{file:string;title:string;deck:string};

// La caja es vinculante. Ajustar sin recortar y rechazar si no hay tamaño legible.
function Box({text,x,y,w,h,max,min=45,color=ink,serif=false}:{
  text:string;x:number;y:number;w:number;h:number;max:number;min?:number;color?:string;serif?:boolean
}){
  if(!text)return null;
  const ctx=document.createElement("canvas").getContext("2d")!;
  const fontFamily=serif?V2_FONT_SERIF:V2_FONT_SANS;
  const weight=serif?700:900;
  for(let size=max;size>=min;size-=2){
    ctx.font=weight+" "+size+"px "+fontFamily;
    const lines=[""];
    for(const word of text.split(/\s+/)){
      const line=lines.length-1, next=(lines[line]+" "+word).trim();
      if(ctx.measureText(next).width>w-8)lines.push(word);
      else lines[line]=next;
    }
    if(lines.length*size*1.12>h||lines.some(l=>ctx.measureText(l).width>w-8))continue;
    return <div style={{position:"absolute",left:x,top:y,width:w,color,fontFamily,fontWeight:weight,
      fontSize:size,lineHeight:1.12,whiteSpace:"pre"}}>{lines.join("\n")}</div>;
  }
  throw new Error("Texto fuera del área editorial");
}

export const Edition:React.FC<Props>=({family,label,value,credit,file,title,deck})=>{
  const dark=family==="registro", fg=dark?paper:ink;
  const band=(x:number,y:number,w:number,h:number,color:string)=>
    <div style={{position:"absolute",left:x,top:y,width:w,height:h,backgroundColor:color}}/>;
  const photo=(x:number,y:number,w:number,h:number,round=0)=>file?
    <Img src={staticFile(file)} style={{position:"absolute",left:x,top:y,width:w,height:h,borderRadius:round,objectFit:"cover"}}/>:null;
  const header=<><Box x={64} y={52} w={493} h={68} max={48} min={36} color={fg} text="LA VOZ RIOJANA"/>
    <Box x={575} y={61} w={440} h={58} max={35} min={25} color={fg} text={label.toUpperCase()}/>
    {band(64,132,952,5,fg)}</>;
  return <AbsoluteFill style={{backgroundColor:dark?ink:family==="cultura"?"#ffdfeb":paper}}>
    {header}
    {family==="agenda"&&<>
      {band(64,180,952,300,blue)}
      <Box x={98} y={207} w={880} h={244} max={202} color="white" text={value}/>
      <Box x={64} y={535} w={930} h={420} max={114} text={title}/>
      {band(64,988,50,50,blue)}
      <Box x={145} y={973} w={860} h={226} max={60} text={deck} serif/>
    </>}
    {family==="cifra"&&<>
      <Box x={52} y={166} w={960} h={410} max={360} color={red} text={value}/>
      {band(64,586,950,16,ink)}
      <Box x={64} y={650} w={920} h={374} max={99} text={title}/>
      <Box x={64} y={1035} w={945} h={172} max={53} text={deck} serif/>
    </>}
    {family==="documento"&&<>
      {band(64,198,12,800,red)}
      <Box x={115} y={185} w={875} h={450} max={116} serif color={red} text={"«"+value+"»"}/>
      <Box x={115} y={683} w={880} h={323} max={84} text={title}/>
      <Box x={115} y={1021} w={880} h={190} max={50} text={deck} serif/>
    </>}
    {family==="cultura"&&<>
      {photo(520,190,490,980,245)}
      <Box x={57} y={215} w={443} h={747} max={101} text={title} serif color="#661342"/>
      <Box x={63} y={957} w={441} h={250} max={46} min={40} text={deck}/>
    </>}
    {dark&&<>
      <Box x={64} y={189} w={930} h={368} max={105} color={fg} text={title}/>
      {band(64,581,950,10,"#ffbe68")}
      {photo(64,640,380,529)}
      <Box x={file?480:64} y={648} w={file?536:940} h={520} max={68} serif color={fg} text={deck}/>
    </>}
    {family==="territorio"&&<>
      {photo(0,178,1080,515)}
      {band(64,624,920,153,ink)}
      <Box x={96} y={646} w={850} h={113} max={91} color="white" text={value}/>
      <Box x={64} y={812} w={962} h={272} max={89} text={title}/>
      <Box x={64} y={1085} w={950} h={138} max={51} text={deck} serif/>
    </>}
    {band(64,1230,952,3,fg)}
    <Box x={64} y={1260} w={949} h={52} max={34} min={28} color={fg} text={credit}/>
  </AbsoluteFill>;
};
