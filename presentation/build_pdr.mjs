/** Build the review draft from committed numerical evidence with Artifact Tool.
 * Run from repo root. Set ARTIFACT_NODE_MODULES, PRESENTATION_SKILL_DIR,
 * ARTIFACT_PYTHON if the bundled runtime is in a different location.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
const ROOT = process.cwd();
const MOD = process.env.ARTIFACT_NODE_MODULES || '/Users/tanmaygupta/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
process.env.RUNTIME_NODE_MODULES ||= MOD;
const SKILL = process.env.PRESENTATION_SKILL_DIR || '/Users/tanmaygupta/.codex/plugins/cache/openai-primary-runtime/presentations/26.1017.22136/skills/presentations';
const PYTHON = process.env.ARTIFACT_PYTHON || '/Users/tanmaygupta/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(MOD,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const { finalizePresentation, resolvePresentationFont, applyPresentationChartFont } = await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')));
const BUILD = path.join(ROOT,'presentation/.build');
const OUT = path.join(ROOT,'presentation/output');
await fs.mkdir(BUILD,{recursive:true}); await fs.mkdir(OUT,{recursive:true});
const read = async p => JSON.parse(await fs.readFile(path.join(ROOT,p),'utf8'));
const study=await read('results/pdr_study/summary.json');
const mesh=await read('results/mesh_validation/mesh_validation.json');
const cell=await read('results/pdk_validation/mzi_validation.json');
const floorplan=await read('results/mesh_validation/placement_concept.json');
const FONT=resolvePresentationFont();
const COL={ink:'#18334F',blue:'#176F94',gold:'#A46D22',muted:'#526475',line:'#C9D3DC',pale:'#EDF3F7',white:'#FFFFFF',orange:'#B95625'};
const p=Presentation.create({slideSize:{width:1280,height:720}});
const mainTimes=[35,60,70,60,110,70,45];
const timings=[];
const nativeCharts=[]; const nativeTables=[];
function text(s,content,x,y,w,h,size=26,opts={}) {
  const sh=s.shapes.add({geometry:'textbox',name:opts.name||content.slice(0,55),position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  sh.text=content;sh.text.style={typeface:FONT,fontSize:size,color:opts.color||COL.ink,bold:!!opts.bold,alignment:opts.align||'left',verticalAlignment:'top',wrap:'square',autoFit:'none',insets:0};
  return sh;
}
function box(s,label,x,y,w,h,opts={}) {
  const sh=s.shapes.add({geometry:'rect',name:label,position:{left:x,top:y,width:w,height:h},fill:opts.fill||COL.pale,line:{fill:opts.line||COL.blue,width:1.5}});
  sh.text=label;sh.text.style={typeface:FONT,fontSize:opts.size||24,color:COL.ink,alignment:'center',verticalAlignment:'middle',insets:8,autoFit:'none'};return sh;
}
function line(s,x1,y1,x2,y2,color=COL.blue,width=2) {
  return s.shapes.add({geometry:'line',position:{left:Math.min(x1,x2),top:Math.min(y1,y2),width:Math.abs(x2-x1),height:Math.abs(y2-y1),verticalFlip:y2<y1},fill:'none',line:{fill:color,width}});
}
function arrow(s,a,b,from='right',to='left',color=COL.blue,kind='straight') {
  return s.shapes.connect(a,b,{kind,fromSide:from,toSide:to,line:{fill:color,width:2},tail:{type:'triangle',width:'sm',length:'sm'}});
}
function slide(title,notes,source,subtitle='') {
  const s=p.slides.add();s.background.fill=COL.white;
  const n=p.slides.items.length;
  text(s,title,58,36,1160,62,42,{bold:true});
  if(subtitle) text(s,subtitle,60,105,1160,45,23,{color:COL.muted});
  text(s,n<=7?`${n} / 7`:`Backup ${n-7}`,1120,680,100,22,16,{align:'right',color:COL.muted});
  if(source)text(s,source,60,679,1030,25,15,{color:COL.muted});
  s.speakerNotes.text=notes+'\n\nEvidence/source: '+source;
  timings.push({slide:n,title,main:n<=7,seconds:n<=7?mainTimes[n-1]:null,speaker:n<=3?'Aparnaa':n<=5?'Tanmay':n<=7?'Sharanya':'As needed'});
  return s;
}
function table(s,values,x,y,w,h,widths,size=23) {
  nativeTables.push(p.slides.items.length);
  const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,columnWidths:widths,values});
  t.borders.assign({fill:COL.line,width:0.7,style:'solid'});
  t.cells.block({row:0,column:0,rowCount:values.length,columnCount:values[0].length}).assign({fill:COL.white,textStyle:{typeface:FONT,fontSize:size,color:COL.ink},margins:{left:10,right:10,top:8,bottom:8}});
  t.cells.block({row:0,column:0,rowCount:1,columnCount:values[0].length}).assign({fill:COL.pale,textStyle:{typeface:FONT,fontSize:size,color:COL.ink,bold:true}});
  return t;
}
function chart(s,type,config) {
  nativeCharts.push(p.slides.items.length);
  // Portable Excel chart snapshots use display precision, while source JSON keeps full precision.
  config.series=config.series.map(series=>({...series,values:series.values?.map(v=>v===null?null:Number(v.toFixed(8)))}));
  const c=s.charts.add(type,{chartFill:COL.white,plotAreaFill:COL.white,chartLine:{fill:'none',width:0},...config});
  applyPresentationChartFont(c,{fontFamily:FONT});return c;
}
const axis=(title,min,max)=>({numberFormatCode:'0.##',title:{text:title,textStyle:{fontSize:20,fill:COL.ink}},textStyle:{fontSize:18,fill:COL.ink},min,max,majorGridlines:{fill:'#E1E7EC',width:0.6}});
async function image(s,rel,x,y,w,h,alt) {
  const b=await fs.readFile(path.join(ROOT,rel));
  s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
const pct=x=>(100*x).toFixed(2)+'%';
const A=study.aggregate;

// 1. Cover, motivation and scope share the first 35 seconds.
{
 const s=slide('Calibration-Aware 4×4 Photonic\nLinear Processor','35 s, Aparnaa. Our project designs a programmable four-mode unitary optical core and asks how much error a measurement-limited calibration can recover. The deliverables are simulations and a chip layout. Neural-network linear operations motivate the core, but we are not claiming an electronic-accelerator speed or energy advantage. Since the proposal, we have made the measurement budget explicit and added thermal sensitivity and a frozen inference comparison.\nSources: https://arxiv.org/abs/1610.02365 ; https://arxiv.org/abs/1603.08788 ; https://arxiv.org/abs/2109.05367','Shen et al. (2017), Clements et al. (2016), Hamerly et al. (2022)');
 s.shapes.items[0].position.height=132;
 text(s,'ECE 8803 preliminary design review\nNovember 3, 2026',60,200,680,78,27,{color:COL.muted});
 text(s,'How much computation accuracy can calibration recover within a fixed measurement budget?',60,330,760,180,38,{bold:true});
 text(s,'y = Ux',900,280,300,90,64,{bold:true,color:COL.blue});
 text(s,'4 coherent inputs\n4 complex outputs\nUnitary target',900,390,300,140,28);
 text(s,'Aparnaa Iyer · Sharanya Dattacharya · Tanmay Gupta',60,575,1130,38,26);
 text(s,'Review draft with behavioral results; physical characterization pending',60,622,1130,30,21,{color:COL.muted});
}
// 2. Explicit on/off chip boundary, all signal types, metrics.
{
 const s=slide('System boundary and targets','60 s, Aparnaa. Four input numbers are encoded in coherent optical fields, including their relative phases. The designed die contains the unitary mesh, thermal controls, interfaces and test structures. The laser, encoder, shared reference, coherent receiver and controller remain external behavioral blocks. A direct power detector cannot recover signed or complex outputs. One acquisition observes all four complex outputs for one known input. Our primary accuracy metric is raw coherent output error at a fixed reference, and optical throughput is separate. The provisional 5% goal applies to the declared lossless phase-only Fourier benchmark. Physical loss, noise, tuning power, speed and bandwidth are not demonstrated.','docs/design/physical-model-contract.md; docs/design/calibration-and-inference-protocol.md');
 const source=box(s,'Coherent\nsource',60,275,170,100);
 const enc=box(s,'Complex\nencoder',300,275,190,100);
 const core=box(s,'4×4 PIC\n6 MZIs + 4 phases',570,260,245,130,{size:25});
 const rx=box(s,'4 parallel coherent\nreceiver channels',900,275,310,100);
 const lo=box(s,'Shared reference',300,155,190,65,{size:23});
 const control=box(s,'Measurement and calibration controller',570,460,640,80,{size:25});
 arrow(s,source,enc);arrow(s,enc,core);arrow(s,core,rx);arrow(s,source,lo,'top','left');arrow(s,lo,rx,'right','top',COL.blue,'elbow');arrow(s,rx,control,'bottom','top',COL.orange);arrow(s,control,core,'top','bottom',COL.orange);
 text(s,'Designed die',590,210,220,32,23,{bold:true,color:COL.blue});
 text(s,'4 fields',488,305,82,28,17);text(s,'4 fields',817,305,83,28,17);
 text(s,'16 phase commands',585,416,250,30,21,{color:COL.orange});
 text(s,'Known probes',303,422,220,30,21,{color:COL.orange});arrow(s,control,enc,'left','bottom',COL.orange);
 text(s,'Accuracy: raw complex output error; provisional <5% in the fixed phase-only benchmark',60,580,1160,35,24);
 text(s,'Readout assumption: stable shared phase reference and four simultaneous I/Q channels',60,625,1160,30,22,{color:COL.muted});
}
// 3. Required editable hierarchical schematic plus representative-cell result.
{
 const s=slide('Six MZIs and sixteen phase controls','70 s, Aparnaa. The mesh has four layers of nearest-neighbor mixing: pairs 01 and 23, then 12, then 01 and 23, then 12. Every MZI has an input phase phi and internal phase theta. Four boundary phases complete 16 controls. The expanded cell uses C2 D(theta) C1 D(phi), acting on column fields. With upper input only, theta sweeps output power between ports; a coherent two-input check exposes phi. A single-cell layout-derived circuit matches the analytical convention in 50 cases. The routed full-core circuit also agrees for the Fourier settings, 12 random control settings and 31 sweep points. These fixtures test connectivity and conventions, with assumed splitting and phase-neutral routes.','results/pdk_validation/mzi_validation.json; results/mesh_validation/mesh_validation.json');
 const ys=[180,245,310,375];
 ys.forEach((y,i)=>{line(s,110,y,1160,y);text(s,'x'+i,65,y-15,42,30,23);text(s,'y'+i,1175,y-15,42,30,23);});
 const cells=[[200,0,0],[200,2,1],[430,1,2],[660,0,3],[660,2,4],[890,1,5]];
 cells.forEach(([x,i,n])=>box(s,`MZI ${n}\nθ${n}, φ${n}`,x,ys[i]-21,120,108,{size:22}));
 ys.forEach((y,i)=>box(s,'ψ'+i,1080,y-20,55,40,{size:22,fill:'#F7EFE4',line:COL.gold}));
 text(s,'12 MZI controls + 4 boundary controls = 16 independently commanded phases',65,415,1150,33,25,{bold:true});
 text(s,'Expanded cell',65,480,420,30,24,{bold:true});
 line(s,90,545,690,545);line(s,90,610,690,610);
 box(s,'φ',165,526,50,38,{size:24});box(s,'C1',285,522,65,106,{size:24});box(s,'θ',425,526,50,38,{size:24});box(s,'C2',575,522,65,106,{size:24});
 text(s,'in 0',65,510,70,25,18);text(s,'in 1',65,628,70,25,18);
 text(s,'Consistency checks',780,480,410,32,25,{bold:true});
 text(s,'MZI: 50 matched cases\nMesh: 13 settings + 31 sweep points\nLargest entry difference: 3.24 × 10⁻¹⁶',780,525,430,112,23);
 text(s,'Ideal fixtures; physical parameters pending',780,640,435,25,18,{color:COL.muted});
}
// 4. Algorithm and assumptions make the calibration observable and budgeted.
{
 const s=slide('Calibration algorithm and measurement budget','60 s, Tanmay. Start with the ideal programmed settings and measure four basis responses. Scan 24 candidate values of each of 16 controls using the end-to-end response. Retain a candidate only when it improves the measured objective. Then run bounded Powell refinement, at most 200 four-basis evaluations, retaining the best measured setting. Powell is local optimization, so there is no global-optimum claim. Verify with 64 separate complex inputs before and after. The inference test requires another 30 inputs per condition. The controller sees measurements and the target, never hidden device errors. Phase spread, splitting spread and thermal coupling are declared sensitivities, not measured fabrication distributions.','experiments/pdr_study.py; results/pdr_study/summary.json');
 table(s,[['Stage','Acquisitions'],['Four-basis baseline','4'],['16 × 24 coordinate settings','1,536'],['Bounded Powell, ≤200 evaluations','≤800'],['Before/after verification','128'],['Before/after inference','60'],['Maximum total per device','2,528']],60,160,650,420,[470,180],24);
 text(s,'Assumed error levels',770,165,440,35,28,{bold:true});
 text(s,'Phase offsets: σ = 0.10 rad\nSplitter power ratio: σ = 0.03\nThermal neighbor coupling: c = 0.02',770,220,440,140,25);
 text(s,'Continuous commands: 0 to 2π\nNo optical loss or readout noise\nStable coherent reference',770,390,440,125,24);
 text(s,'Thermal adjacency follows neighboring control indices; geometry-based coupling remains pending.',770,525,440,80,21,{color:COL.muted});
 text(s,'One acquisition applies one input and reads all four complex outputs. Calibration alone: ≤2,340.',60,622,1150,34,22,{color:COL.muted});
}
// 5. Native data chart and unselected inference finding.
{
 const s=slide('Optical error falls, but inference can worsen','110 s, Tanmay. These are behavioral simulations at one fixed Fourier target. Phase, splitter and combined scenarios each have five prespecified virtual devices. Thermal-only has one deterministic device, not five independent samples. Median field error falls from 16.80 to 5.15 percent for phase offsets, 5.13 to 2.40 percent for splitter errors and 45.12 to 11.75 percent for combined errors. Two of the five phase cases meet the provisional 5 percent benchmark. Nineteen of twenty unique studies including the thermal sensitivity hit the refinement budget. The frozen Iris classifier reaches 29 of 30 in the ideal case. One phase case improves, splitter cases are unchanged, all five combined cases lose one correct prediction, and thermal-only falls from 29 to 26. The calibration objective is optical field error, not classification margin. Lower average field error does not guarantee better decisions on this small test set. We keep these negative results.','results/pdr_study/summary.json; fixed Iris split, 90 train / 30 validation / 30 test');
 const ks=['phase_only','splitter_only','thermal_only','combined'];
 chart(s,'bar',{position:{left:65,top:170,width:680,height:370},categories:['Phase\n(n=5)','Splitter\n(n=5)','Thermal\n(n=1)','Combined\n(n=5)'],series:[{name:'Before',values:ks.map(k=>100*A[k].before_raw_output_error),fill:COL.orange},{name:'After',values:ks.map(k=>100*A[k].after_raw_output_error),fill:COL.blue}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:21,fill:COL.ink}},barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{textStyle:{fontSize:19,fill:COL.ink}},yAxis:axis('Raw output field error (%)',0,60),dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0',textStyle:{fontSize:17,fill:COL.ink}}});
 text(s,'Frozen inference test',800,165,400,40,28,{bold:true});
 text(s,'Ideal: 29 / 30 correct',800,220,400,40,28,{color:COL.blue,bold:true});
 text(s,'Phase: 1 improves, 4 unchanged\nSplitter: all 5 unchanged\nCombined: all 5 lose 1 prediction\nThermal: 29 / 30 becomes 26 / 30',800,292,410,175,24);
 text(s,'Each test example is 3.33 percentage points. The classifier stays frozen.',800,505,410,80,23,{color:COL.muted});
 text(s,'19 / 20 runs stop at the optimization budget. Lossless, noiseless behavioral model.',60,602,1150,30,24,{bold:true});
 text(s,'Bars show medians for the n=5 scenarios and one deterministic thermal result. No yield claim.',60,641,1150,28,20,{color:COL.muted});
}
// 6. Actual geometry and updated reserved die area.
{
 const s=slide('Routed core and preliminary die placement','70 s, Sharanya. The bare optical core now contains actual routed geometry, six MZIs and four output heaters. Its bounding box is 4.116 by 0.311 millimeters. Twenty-four links and bypasses contribute 8.502 millimeters of length, excluding internal cells. Every internal optical port is connected or exposed as an external port. The revised 5.4 by 1.8 millimeter die concept reserves 36 heater pads and 14 optical interfaces, including a reference MZI and loopback. Those interface markers and metal fanout are still reservations. The old 4.4 millimeter die estimate is superseded because the routed core is larger. GDS export and reopen pass; no course-rule DRC has run. Physical routing phase and loss are not yet in the circuit fixtures.','results/mesh_validation/mesh_validation.json; placement_concept.json');
 await image(s,'results/mesh_validation/full_die_placement_concept.png',55,135,1170,360,'Revised dimensioned die placement concept with actual core geometry and reserved interfaces');
 text(s,'Built optical core',60,520,530,35,27,{bold:true});
 text(s,'4.116 × 0.311 mm\n24 routed links, 36 optical connections\nGDS export and reopen passed',60,565,540,100,24);
 text(s,'Full-die placement estimate',685,520,530,35,27,{bold:true});
 text(s,'5.4 × 1.8 mm = 9.72 mm²\n36 pads and 14 interfaces reserved\nMetal, coupling structures and DRC pending',685,565,535,100,24);
}
// 7. Specific risks and questions, not a claim of finished hardware.
{
 const s=slide('Remaining physical checks and review questions','45 s, Sharanya. The next measurements are waveguide MODE extraction and the selected coupler scattering response in FDTD. We have found a 200 versus 220 nanometer core-height difference between the tutorial and installed generic stack, so the initial scripts explicitly label their geometry assumptions. Heater efficiency, real thermal adjacency and route loss remain to be sourced or modeled. We request confirmation of the permitted custom cell and coherent external boundary, the intended stack and heater parameters, and the current DRC deck. We keep the complete four-mode architecture; a two-mode fallback is reserved for a genuine implementation blocker. Before Tuesday, the team must reproduce and review the evidence and rehearse the talk.','docs/simulation/fastx-runbook.md; docs/pdr/feedback.md');
 table(s,[['Open item','Next evidence'],['Drawn coupler may not split 50:50','MODE supermodes, then full-coupler FDTD'],['Routing phase, loss and thermal coupling','Extracted/sourced parameters and rerun'],['Full-chip interfaces and design rules','Pad/coupler integration and supplied-rule DRC']],60,165,1150,245,[510,640],25);
 text(s,'Questions for the review',60,460,1130,40,29,{bold:true});
 text(s,'Confirm the custom MZI and external coherent-readout boundary.\nWhich stack, heater parameters and DRC deck should govern the final design?',60,515,1130,90,27);
 text(s,'PDR status: circuit consistency and behavioral evidence ready; physical characterization remains open.',60,627,1150,35,22,{color:COL.muted});
}
// Backup 1: native theta and phi sweeps.
{
 const s=slide('MZI phase sweeps','Backup. Balanced couplers use C=[[1,i],[i,1]]/sqrt(2). For x=[1,0], powers are sin²(theta/2) and cos²(theta/2), independent of phi. Phi changes the common complex phase for that input, so single-input powers cannot test it. For x=[1,1]/sqrt(2), theta=pi/2, output powers are (1+cos(phi))/2 and (1-cos(phi))/2. These curves match the convention tested against the drawn-cell SAX response.','models/mesh.py; results/pdk_validation/phase_sweeps.csv');
 const vals=Array.from({length:41},(_,i)=>i/20),cat=vals.map(x=>x.toFixed(2));
 for(const [j,kind]of ['theta','phi'].entries()){
  const v=vals.map(x=>kind==='theta'?Math.sin(x*Math.PI/2)**2:(1+Math.cos(x*Math.PI))/2);
  chart(s,'scatter',{position:{left:60+j*600,top:205,width:555,height:365},title:kind==='theta'?'One active input':'Two equal coherent inputs',titleTextStyle:{fontSize:26,fill:COL.ink},series:[{name:'Upper output',xValues:vals,values:v,line:{fill:COL.blue,width:3}},{name:'Lower output',xValues:vals,values:v.map(x=>1-x),line:{fill:COL.orange,width:3}}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:20,fill:COL.ink}},xAxis:{min:0,max:2,majorUnit:0.5,numberFormatCode:'0.0',title:{text:(kind==='theta'?'θ':'φ')+' / π (rad / π)',textStyle:{fontSize:21,fill:COL.ink}},textStyle:{fontSize:16,fill:COL.ink}},yAxis:axis('Output / input power',0,1),scatterOptions:{style:'line'}});
 }
 text(s,'Left: x = [1, 0], φ = 0. Right: x = [1, 1] / √2, θ = π/2.',60,610,1140,36,25);
}
// Backup 2: error definitions and optical loss.
{
 const s=slide('Error definitions and optical throughput','Backup. Raw error is relative complex-field Frobenius error with a fixed phase and gain reference. It can exceed 100 percent when vectors point in different complex directions; it is not power loss or classification error. The optional common-phase alignment is diagnostic only. Uniform attenuation changes raw error even when the unitary transformation shape is exact, so physical loss requires its own throughput metric and explicitly stated accuracy condition.','docs/design/calibration-and-inference-protocol.md; analytical attenuation calculation');
 text(s,'Raw output error = ‖TX − UX‖F / ‖UX‖F',60,170,1140,56,38,{bold:true});
 text(s,'Mean basis-input throughput η = ‖T‖F² / 4\nInsertion loss = −10 log₁₀(η)',60,260,1130,95,30);
 table(s,[['Uniform loss','Field scale','Raw error for T = aU'],... [0,0.5,1,3].map(d=>[d+' dB',(10**(-d/20)).toFixed(4),pct(1-10**(-d/20))])],60,375,900,255,[250,280,370],23);
 text(s,'No fitted gain or phase correction enters the primary metric.',60,638,1150,30,22,{color:COL.muted});
}
// Backup 3: thermal sensitivity with unchanged phase/splitter draws.
{
 const s=slide('Thermal sensitivity of one fixed virtual device','Backup. Phase and splitter draws from seed 42 stay fixed while the provisional nearest-index coupling coefficient changes. The 0.02 case is the same actual run as combined42 and is counted once. Stronger c cases show classification recovery but are not substituted for the combined study, where accuracy worsens. Raw field error above 100 percent reflects complex-vector distance. No temperature or physical heater-distance claim follows from this coupling matrix.','results/pdr_study/summary.json, thermal_sensitivity');
 const tc=study.thermal_sensitivity;
 chart(s,'scatter',{scatterOptions:{style:'lineWithMarkers'},position:{left:60,top:170,width:680,height:380},series:[{name:'Before',xValues:tc.map(x=>x.thermal_coefficient),values:tc.map(x=>100*x.held_out_error_before),line:{fill:COL.orange,width:3},marker:{symbol:'circle',size:6}},{name:'After',xValues:tc.map(x=>x.thermal_coefficient),values:tc.map(x=>100*x.held_out_error_after),line:{fill:COL.blue,width:3},marker:{symbol:'circle',size:6}}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:20,fill:COL.ink}},xAxis:{min:0,max:0.1,majorUnit:0.02,numberFormatCode:'0.00',title:{text:'Induced / commanded phase ratio c',textStyle:{fontSize:20,fill:COL.ink}},textStyle:{fontSize:20,fill:COL.ink}},yAxis:axis('Raw output field error (%)',0,180)});
 table(s,[['c','Correct before / after'],...tc.map(x=>[x.thermal_coefficient.toFixed(2),`${x.inference_before_correct} / ${x.inference_after_correct}`])],800,190,400,300,[100,300],23);
 text(s,'Same 30 test examples\nIdeal reference: 29 correct',800,525,400,75,24);
 text(s,'σphase = 0.10 rad, σsplit = 0.03; seed 42 fixed. Thermal adjacency is an assumed sensitivity.',60,623,1150,40,22,{color:COL.muted});
}
// Backup 4: all inference outcomes rather than selected successes.
{
 const s=slide('Frozen inference protocol and complete outcomes','Backup. The dataset has 150 examples, four real features and three classes. A stratified 90/30/30 split uses seed 8803. Standardization and a common amplitude scale use training data only. The classifier is logistic regression on the real and imaginary outputs of the fixed Fourier transform. Validation selects C=100 from a declared candidate list. The scaler, optical target and readout weights remain frozen. No test labels enter calibration. Test input norm reaches 1.0031, so an ideal unsaturated encoder is assumed. Each list preserves seeds 40 through 44; deterministic nominal/thermal rows appear once. The fixed invertible transform does not establish a learned optical network or computational acceleration.','results/pdr_study/inference_protocol.json; scikit-learn Iris dataset');
 table(s,[['Scenario','n','Before correct / 30','After correct / 30'],...['nominal','phase_only','splitter_only','thermal_only','combined'].map(k=>[k.replace('_only','').replace('_',' '),String(A[k].unique_devices),A[k].inference_before_correct_counts.join(', '),A[k].inference_after_correct_counts.join(', ')])],60,160,1150,350,[245,80,410,415],24);
 text(s,'90 train / 30 validation / 30 test, seed 8803. Train-only scaling. Validation-selected readout.',60,552,1150,60,24);
 text(s,'All conditions share the same frozen classifier and test set. No label-based optical calibration.',60,622,1150,35,23,{bold:true});
}
// Backup 5: physical simulation queue; no fabricated licensed results.
{
 const s=slide('FastX simulation queue','Backup. User has access to MODE and FDTD. Run the waveguide setup in a new empty MODE project and inspect the cross-section before solving. Start with an explicitly simplified 500 × 220 nm vertical-wall Si core in uniform silica, then compare against the tutorial 200 nm thickness and account for the generic stack 10-degree sidewall/finite BOX as needed. Identify the TE-like mode using fields and polarization, not an assumed mode index. Refine mesh and domain. Coupled supermode splitting estimates only the uniform 20 µm section. Full-coupler FDTD imports actual 100 µm planar geometry with S-bends; one excitation gives one S column, not a full 4×4 S matrix. Check memory before launch. Route phase and thermal models must be updated separately.','docs/simulation/fastx-runbook.md; simulation/lumerical/');
 table(s,[['Priority / tool','Question answered','Export'],['1. MODE waveguide','Guided mode and cross-section validity','neff, fields, mesh/domain comparison'],['2. MODE coupled section','Even/odd splitting and initial coupling estimate','Mode fields, Δneff, estimate vs wavelength'],['3. FDTD full coupler','Actual S-bend-inclusive scattering','Complex mode amplitudes, power, convergence'],['4. Circuit model update','Effect on the computation core','Matched references, new error/loss results'],['Later. Thermal model / supplied data','Phase versus drive and physical crosstalk','Heater efficiency and coupling provenance']],60,165,1150,365,[280,440,430],23);
 text(s,'Current scripts build geometry only. No licensed numerical solve has run for these artifacts.',60,570,1150,40,25,{bold:true});
 text(s,'200 nm tutorial and 220 nm generic-stack assumptions stay separate until confirmed.',60,625,1150,34,23,{color:COL.muted});
}
// Backup 6: interface accounting, not misleading access-port counts.
{
 const s=slide('Optical and electrical interface accounting','Backup. Six MZIs use two heater controls each and four output phases add four, totaling 16 core heaters. Each heater has two electrical terminal groups. The course geometry exposes each terminal in four directional access ports: 128 access directions represent 32 core terminals, not 128 heaters. Add a standalone two-control reference MZI for four more terminals. Thus 36 pads assume independent two-terminal wiring. Four inputs/four outputs plus four reference-MZI ports and two loopback ports total 14 optical interfaces. Optical core connectivity is checked; metal continuity, packaging, coupling structures and DRC are not.','results/mesh_validation/control_map.json; placement_concept.json');
 table(s,[['Structure','Controls','Electrical terminals','Optical interfaces'],['6 MZIs in core','12','24','Internal to core'],['4 output phases','4','8','Core total: 8'],['Standalone reference MZI','2','4','4'],['Loopback','0','0','2'],['Full-die reservation','18','36 pads','14 interfaces']],60,175,1150,345,[390,160,290,310],24);
 text(s,'128 directional access ports in the core represent 32 terminal groups.',60,570,1150,40,27,{bold:true});
 text(s,'Logical pad assignments exist; metal routes and electrical continuity remain to be verified.',60,624,1150,35,23,{color:COL.muted});
}
// Backup 7: primary sources and an honest assistance statement.
{
 const s=slide('References and assistance disclosure','Backup. Literature motivates the architecture and error question, not a claim that this implementation reproduces published performance. This review draft includes AI-assisted reference code, numerical analysis, figures and slide drafting. The team must develop and review its submitted material and record contributions/disclosure under course policy. Licensed physical results are currently pending.\nhttps://arxiv.org/abs/1610.02365\nhttps://arxiv.org/abs/1603.08788\nhttps://arxiv.org/abs/2109.05367\nhttps://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html','Primary papers, course handouts and saved experiment records');
 text(s,'Shen et al.  Deep learning with coherent nanophotonic circuits\nNature Photonics 11, 441–446 (2017). DOI: 10.1038/nphoton.2017.93',60,165,1150,85,26);
 text(s,'Clements et al.  Optimal design for universal multiport interferometers\nOptica 3, 1460–1465 (2016). DOI: 10.1364/OPTICA.3.001460',60,275,1150,85,26);
 text(s,'Hamerly et al.  Asymptotically fault-tolerant programmable photonics\nNature Communications 13, 6831 (2022). DOI: 10.1038/s41467-022-34308-3',60,385,1150,85,26);
 text(s,'Assistance in this draft: reference code, numerical analysis, figures and slide drafting.\nTeam contribution record and submission disclosure remain to be completed.',60,535,1150,90,24,{color:COL.muted});
}

const stem='ECE8803_PDR_Review_Draft';
const finalPath=path.join(OUT,stem+'.pptx');
const candidatePath=path.join(BUILD,'candidate-'+Date.now()+'.pptx');
await (await PresentationFile.exportPptx(p)).save(candidatePath);
await fs.writeFile(path.join(BUILD,'timing.json'),JSON.stringify(timings,null,2)+'\n');
await fs.writeFile(path.join(OUT,'speaker-notes.md'),'# PDR review draft: speaker notes\n\n'+p.slides.items.map((s,i)=>'## '+(i+1)+'. '+timings[i].title+'\n\n'+s.speakerNotes.text+'\n').join('\n'));
for(let i=0;i<p.slides.items.length;i++){
 const s=p.slides.items[i];
 await fs.writeFile(path.join(BUILD,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await (await p.export({slide:s,format:'png',scale:1})).arrayBuffer()));
 await fs.writeFile(path.join(BUILD,`slide-${String(i+1).padStart(2,'0')}.layout.json`),await (await s.export({format:'layout'})).text());
}
await fs.writeFile(path.join(BUILD,'montage.webp'),new Uint8Array(await (await p.export({format:'webp',montage:true})).arrayBuffer()));
await fs.mkdir(path.join(BUILD,'validated'),{recursive:true});
const verifiedPath=path.join(BUILD,'validated','verified-'+Date.now()+'.pptx');
await finalizePresentation({workspaceDir:ROOT,candidatePath,finalPath:verifiedPath,pythonExecutable:PYTHON,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...new Set(nativeTables)].flatMap(x=>typeof x==='number'?['--require-native-table-slide',String(x)]:[x]),explicitTotalSlideCount:14,requiredNativeTableOwnerSlides:[...new Set(nativeTables)],requiredNativeChartOwnerSlides:[...new Set(nativeCharts)],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(BUILD,'validation-'+Date.now()+'.json')});
await fs.copyFile(verifiedPath,finalPath);
// The bundled PDF exporter cannot resolve its standard-font resource on this host.
// Preserve the exact Artifact Tool slide rendering as a high-resolution PDF preview;
// the PPTX retains editable text, tables, diagrams and quantitative charts.
for(let i=0;i<p.slides.items.length;i++) {
 await fs.writeFile(path.join(BUILD,`pdf-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await (await p.export({slide:p.slides.items[i],format:'png',scale:2})).arrayBuffer()));
}
execFileSync(PYTHON,[path.join(ROOT,'presentation/export_preview_pdf.py'),BUILD,path.join(OUT,stem+'.pdf')],{stdio:'inherit'});
const evidenceFiles=['results/pdr_study/summary.json','results/mesh_validation/mesh_validation.json','results/mesh_validation/placement_concept.json','results/pdk_validation/mzi_validation.json','presentation/build_pdr.mjs'];
const sourceHashes={};for(const file of evidenceFiles)sourceHashes[file]=createHash('sha256').update(await fs.readFile(path.join(ROOT,file))).digest('hex');
await fs.writeFile(path.join(OUT,'manifest.json'),JSON.stringify({status:'review draft; team review and licensed physical simulation pending',main_slide_count:7,backup_slide_count:7,main_seconds:mainTimes.reduce((a,b)=>a+b,0),transition_buffer_seconds:30,font:FONT,source_sha256:sourceHashes,slides:timings,physical_simulations:'not run',pdf_format:'high-resolution rendered preview; editable charts and text are in PPTX',files:[stem+'.pptx',stem+'.pdf']},null,2)+'\n');
console.log(JSON.stringify({pptx:finalPath,pdf:path.join(OUT,stem+'.pdf'),slides:p.slides.items.length,font:FONT}));
