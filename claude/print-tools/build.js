// build.js BOOK : Fireside print test, 7x10, two columns, footnotes
const fs=require('fs');
const {Document,Packer,Paragraph,TextRun,Header,AlignmentType,SectionType,PageNumber,
  FootnoteReferenceRun,TabStopType,BorderStyle,LineRuleType}=require('docx');
const BOOK=process.argv[2];
const D=JSON.parse(fs.readFileSync(`/home/claude/print/${BOOK}.print.json`,'utf8'));
const GOLD='9B7B52',BROWN='5C3A1E',DARK='2C1A0E',BODY='1A1A1A';
const F='Georgia';
const SZ=+(process.env.SZ||17), LEAD=+(process.env.LEAD||200);   // 8.5 pt on 10 pt (LEAD in twips)
const FSZ=14, FLEAD=170;          // 7 pt on 8.5 pt
const PW=10080,PH=14400, MI=1260, MO=720, MT=+(process.env.MT||900), MB=+(process.env.MB||820);
const footnotes={}; let fid=1;
const run=(t,o={})=>new TextRun({text:t,font:F,size:SZ,color:BODY,...o});
function fnPara(n){
  return new Paragraph({spacing:{before:0,after:20,line:FLEAD,lineRule:LineRuleType.EXACT},alignment:AlignmentType.JUSTIFIED,
    children:[new TextRun({text:n.ref+' ',font:F,size:FSZ-1,bold:true,color:GOLD}),
      new TextRun({text:n.orig+'. ',font:F,size:FSZ,italics:true,color:DARK}),
      new TextRun({text:n.why,font:F,size:FSZ,color:BODY})]});
}
const children=[];
children.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{before:240,after:60},
  children:[new TextRun({text:BOOK.toUpperCase(),font:F,size:40,bold:true,color:DARK,characterSpacing:60})]}));
children.push(new Paragraph({alignment:AlignmentType.CENTER,spacing:{before:0,after:200},
  border:{bottom:{style:BorderStyle.SINGLE,size:6,color:GOLD,space:6}},
  children:[new TextRun({text:'The Fireside Bible',font:F,size:16,italics:true,color:BROWN})]}));
const body=[];
for(const c of Object.keys(D).sort((a,b)=>a-b)){
  const {blocks,notes}=D[c]; const byV={};
  for(const n of notes){ (byV[n.v]=byV[n.v]||[]).push(n); }
  let first=true;
  body.push(new Paragraph({style:'ChapRef',keepNext:true,spacing:{before:0,after:0,line:20,lineRule:LineRuleType.EXACT},children:[new TextRun({text:c,font:F,size:2,color:'FFFFFF'})]}));
  for(const b of blocks){
    if(b.heading){
      const t=b.heading.replace(/\s*·.*$/,'');
      body.push(new Paragraph({keepNext:true,spacing:{before:first?(c==='1'?60:300):120,after:30},
        children:[new TextRun({text:t.toUpperCase(),font:F,size:13,bold:true,color:BROWN,characterSpacing:10})]}));
    }
    const runs=[]; let ital=false;
    // *...* in the text is italic (Selah, psalm titles, music notes); a span may cross a verse number
    const txt=(t)=>{ t.split('*').forEach((p,k)=>{ if(k>0) ital=!ital; if(p) runs.push(run(p,ital?{italics:true}:{})); }); };
    b.segs.forEach(([v,t],i)=>{
      if(first && i===0){
        runs.push(new TextRun({text:c,style:'ChapNum',font:F,size:34,bold:true,color:GOLD})); runs.push(new TextRun({text:' ',font:F,size:34}));
      } else if(v){
        runs.push(new TextRun({text:String(v),font:F,size:11,bold:true,color:GOLD,superScript:true}));
        runs.push(run(' '));
      }
      txt(t+(i<b.segs.length-1?' ':''));
      if(v && byV[v]){ for(const n of byV[v]){ footnotes[fid]={children:[fnPara(n)]}; runs.push(new FootnoteReferenceRun(fid)); fid++; } delete byV[v]; }
    });
    first=false;
    if(b.kind==='poetry'){
      body.push(new Paragraph({spacing:{before:0,after:0,line:LEAD,lineRule:LineRuleType.EXACT},indent:{left:360,hanging:240},children:runs}));
    } else {
      body.push(new Paragraph({alignment:AlignmentType.JUSTIFIED,spacing:{before:0,after:0,line:LEAD,lineRule:LineRuleType.EXACT},indent:{firstLine:200},children:runs}));
    }
  }
  // any notes whose verse wasn't placed: attach to the last paragraph
  for(const v of Object.keys(byV)) for(const n of byV[v]){ footnotes[fid]={children:[fnPara(n)]}; body.push(new Paragraph({children:[new FootnoteReferenceRun(fid)]})); fid++; }
}
const hdr=(even)=>new Header({children:[new Paragraph({
  border:{bottom:{style:BorderStyle.SINGLE,size:4,color:GOLD,space:3}},spacing:{after:0},
  children:[new TextRun({text:'HEADMARK',font:F,size:15,color:'FFFFFF'})]})]});
const page={size:{width:PW,height:PH},margin:{top:MT,bottom:MB,left:MI,right:MO,header:500,footer:400}};
const doc=new Document({evenAndOddHeaderAndFooters:true,footnotes,
  styles:{characterStyles:[{id:'ChapMark',name:'ChapMark',run:{font:F,size:2,color:'FFFFFF'}},{id:'ChapNum',name:'ChapNum',run:{font:F,size:34,bold:true,color:GOLD}},{id:'FootnoteReference',name:'footnote reference',run:{superScript:true,size:11,italics:true,color:BROWN,font:F}}],
          paragraphStyles:[{id:'ChapRef',name:'ChapRef',run:{size:2,color:'FFFFFF',font:F},paragraph:{spacing:{before:0,after:0,line:20,lineRule:LineRuleType.EXACT}}},{id:'FootnoteText',name:'footnote text',run:{size:FSZ,font:F}}]},
  sections:[
   {properties:{page},headers:{default:hdr(false),even:hdr(true)},children},
   {properties:{page,type:SectionType.CONTINUOUS,column:{count:2,space:300}},headers:{default:hdr(false),even:hdr(true)},children:body}
  ]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync(`/home/claude/print/${BOOK}_test.docx`,b);console.log('footnotes',fid-1,'paras',body.length);});
