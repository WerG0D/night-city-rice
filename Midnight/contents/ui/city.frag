#version 440
layout(location=0) in vec2 qt_TexCoord0;
layout(location=0) out vec4 fragColor;
layout(std140,binding=0) uniform buf {
 mat4 qt_Matrix;
 float qt_Opacity;
 float clockTime;
 vec4 low;
 vec4 mid;
 vec4 high;
 vec4 air;
 float eventId;
 float eventPhase;
} u;
layout(binding=1) uniform sampler2D city;
layout(binding=2) uniform sampler2D glow;
layout(binding=3) uniform sampler2D glyph;
layout(binding=4) uniform sampler2D lights;
layout(binding=5) uniform sampler2D neon;
layout(binding=6) uniform sampler2D portrait;
float noise(vec2 p){
 vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
 a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
float band(int i){
 i=clamp(i,0,15);
 return i<4?u.low[i]:i<8?u.mid[i-4]:i<12?u.high[i-8]:u.air[i-12];
}
const float ramp[14]=float[14](32.,46.,58.,45.,61.,43.,120.,111.,88.,37.,38.,35.,64.,64.);
void main(){
 vec2 uv=qt_TexCoord0,grid=vec2(320,90),p=floor(uv*grid),cell=fract(uv*grid);
 float eventId=u.eventId;
 float t=u.clockTime,x=p.x,y=p.y,bass=max(u.low.x,max(u.low.y,u.low.z));
 float treble=max(u.air.x,max(u.high.w,u.air.y));
 vec3 tag=texture(lights,(p+.5)/grid).rgb;
 float mids=max(u.mid.x,u.mid.y);
 bool signLit=tag.b>.1;
 vec2 src=p;
 float wave=0.;
 bool water=y>=70.;
 if(water){
  float h=y-70.;
  wave=sin(h*2.18+t*2.3+x*.093)+sin(h*1.33-t*1.6+x*.031)+sin(x*.25+t+h);
  src=vec2(x+floor(wave*(1.+h*.16)),68.-floor(h*1.85+wave*1.6));
 }
 vec3 color=texture(city,(src+.5)/grid).rgb;
 vec3 halo=texture(glow,water?(src+.5)/grid:uv).rgb;
 float rng=noise(p);
 float l=max(max(color.r,color.g),color.b);
 float ch=ramp[int(clamp(floor(l*12.+rng*1.75),0.,13.))];
 vec3 ice=vec3(.20,.96,1.),rose=vec3(1.,.11,.42);
 if(water){
  float f=x/20.;
  float power=mix(band(int(f)),band(int(f)+1),smoothstep(0.,1.,fract(f)));
  float ripple=.45+.25*wave+.35*rng;
  color=(color*.88+halo*.6)*max(.05,ripple)*(.93+power*1.6);
  halo*=.56+.45*power;ch=wave>.8?61.:rng>.5?45.:126.;
  // The reflected meter starts below the quay and grows down into water.
  int b=int(abs(x-159.5)/8.);
  float amp=band(b);
  if(b<16 && y>=71. && y<71.+floor(amp*8.) && mod(x,8.)<6.){
   float strength=(.66-.05*(y-71.))*(.91+.08*wave);
   color=mix(color,mix(ice,rose,float(b)/15.),strength);
   ch=61.;
  }
 }else{
  vec3 light=texture(neon,uv).rgb;
  halo+=light.r*vec3(1.,.025,.06)*bass*1.55
       +light.g*vec3(.26,1.,.46)*mids*1.15
       +light.b*vec3(1.,.55,.14)*treble*1.25;
  if(signLit){
   float beat=tag.b<.36?bass:tag.b<.75?mids:treble;
   ch=64.;color=color*(.94+.38*beat)+vec3(.025+.075*beat);
  }else if(tag.r>.5){
   float power=band(int(noise(floor(p/vec2(3.,2.)))*16.));
   color*=.85+.75*power;
  }else if(tag.g>.5){
   color*=.92+.40*bass;
  }
  for(int a=0;a<4;a++){
   float k=float(a),dir=mod(k,2.)*2.-1.;
   float lane=8.+k*11.;
   float dx=mod(t*(13.+k*3.)+k*83.-x*dir,360.);
   if(!signLit&&y==lane&&dx<13.){
    color=(dir>0.?ice:rose)*(1.-dx/14.);ch=dx<3.?62.:45.;halo+=color*.55;
   }
  }
 }
 float drops=noise(vec2(x,floor(y-t*(11.+noise(vec2(x,8.))*12.))));
 if(!signLit && drops>.989){
  color=mix(color,ice,.32+.35*treble);ch=47.;
 }
 // An orbital shuttle rises behind the skyline every 24 seconds.
 float age=mod(t+3.,24.);
 if(eventId==0. && age<12. && x>102. && x<145. && y<40.){
  float nose=39.-3.1*age-.47*age*age;
  float dy=y-floor(nose);
  float dx=x-floor(118.+.13*age*age);
  float clearance=1.-smoothstep(32.,40.,y);
  if(dy>=0. && dy<7. && abs(dx)<=3.){
   float glyphId=0.;
   if(dy==0. && dx==0.)glyphId=94.;
   if(dy==1. && abs(dx)==1.)glyphId=dx<0.?47.:92.;
   if(dy>=2. && dy<=5. && abs(dx)<=1.)glyphId=abs(dx)==1.?124.:(dy==2.?79.:35.);
   if(dy>=4. && abs(dx)==dy-2. && dy<=5.)glyphId=dx<0.?47.:92.;
   if(dy==6. && abs(dx)<=3.)glyphId=abs(dx)<2.?87.:61.;
   if(glyphId>0.){
    ch=glyphId;
    color=mix(color,dy==2.&&dx==0.?ice:dy>=5.?rose:vec3(.91,.96,1.),clearance);
    halo+=ice*.24*clearance;
   }
  }else if(dy>=7. && dy<32.){
   float h=dy-7.;
   float past=max(0.,age-h/(3.1+.75*age));
   float offset=x-118.-.13*past*past+.07*h*sin(t*1.6+h*.42);
   float heat=exp(-h*.13)*exp(-abs(offset)*.65)*clearance;
   halo+=vec3(1.,.26,.08)*heat*1.55;
   if(abs(offset)<1.8+h*.09 && rng<1.3-h*.047){
    ch=h<4.?86.:h<10.?58.:46.;
    color=mix(color,mix(vec3(1.,.78,.28),rose,clamp(h*.16,0.,1.)),clearance*exp(-.087*h));
   }
  }
 }
 // Hijack the light sources, leaving the water and skyline silhouettes intact.
 float f=u.eventPhase;
 float takeover=eventId>0.?smoothstep(0.,.115,f)*(1.-smoothstep(.86,1.,f)):0.;
 if(takeover>0.){
  float phase=f*10.;
  float column=noise(vec2(floor(x/3.),3.));
  float pulse=.5+.5*sin(phase*9.+column*19.+y*.3);
  float sweep=fract(.012*x-.026*y-phase*.42);
  float peak=smoothstep(.62,1.,sweep)*(1.-smoothstep(.94,1.,sweep));
  vec3 hot=mix(vec3(.90,.018,.42),vec3(1.,.23,.74),.3+.6*pulse);
  float lum=max(color.r,max(color.g,color.b));
  float aura=max(halo.r,max(halo.g,halo.b));
  float drive=.8+.25*bass+.42*peak;
  if(tag.r>.5){
   float seed=noise(vec2(floor(x/3.),floor(y/2.)));
   float blink=smoothstep(-.7,.55,sin(phase*(5.+seed*8.)+seed*52.));
   drive+=1.22*blink-.43;
   lum=max(lum,.48);
   if(blink>.65)ch=64.;
  }
  // Rebuild the sign floors so neither lettering nor its glow survives.
  bool east=x>=266. && x<=300. && y>=7. && y<=46.;
  bool centre=x>=190. && x<=264. && y>=17. && y<=40.;
  bool west=x>=31. && x<=63. && y>=14. && y<=31.;
  if(east || centre || west || signLit){
   float seed=noise(vec2(floor(x/3.),y));
   float activeLight=smoothstep(.0,.85,sin(phase*7.+seed*19.+x*.06));
   float pane=mod(x,3.)<2. && mod(y,2.)==0. && seed>.41 ? 1. : 0.;
   lum=.06+pane*(.16+.64*activeLight);
   aura=.044+lum*.24;
   if(takeover>.4) ch=pane>.5?35.:46.;
  }
  vec3 tint=hot*lum*drive;
  if(water)tint*=.8+.5*pulse;
  float trail=mod(y-18.*phase-column*90.,90.);
  if(!water && trail<8. && column>.78 && !signLit){
   ch=rng>.5?49.:48.;
   tint+=hot*(1.-trail/8.)*.53;
  }
  color=mix(color,tint,takeover);
  halo=mix(halo,hot*aura*(.72+.44*peak),takeover);
 }
 float ink=texture(glyph,vec2((ch+cell.x)/128.,cell.y)).r;
 vec3 result=vec3(.007,.009,.034)+color*(.065+ink*1.09)+halo*.43;
 if(takeover>0. && y<48.){
  // All three projections sample the same tiny source with a finer ASCII grid.
  int id=x<150.?0:x<263.?1:2;
  vec2 center=id==0?vec2(47.,22.):id==1?vec2(228.,27.):vec2(283.,26.);
  float size=id==0?51.:id==1?53.:39.;
  vec2 pos=(uv*grid-center)*vec2(1.,2.)/size;
  float jitter=noise(vec2(floor(pos.y*22.),floor(f*68.)+float(id)));
  float glitch=pow(.5+.5*sin(f*33.+float(id)*2.),12.);
  pos.x+=step(.78,jitter)*(jitter-.87)*glitch*.64;
  pos.y+=.012*sin(f*21.+float(id)*1.2);
  float dist=length(pos);
  float shade=1.-smoothstep(.36,.65,dist);
  result*=1.-.92*shade*takeover;
  if(abs(pos.x)<.5 && abs(pos.y)<.5){
   vec2 cells=vec2(92.,62.);
   vec2 local=(pos+.5)*cells;
   vec3 sampleColor=texture(portrait,(floor(local)+.5)/cells).rgb;
   float value=max(max(sampleColor.r,sampleColor.g),sampleColor.b);
   if(value>.185){
    float symbol=ramp[int(clamp(floor(value*12.+noise(floor(local))*1.9),1.,13.))];
    float mask=texture(glyph,vec2((symbol+fract(local.x))/128.,fract(local.y))).r;
    vec3 lit=sampleColor;
    if(sampleColor.r>.6 && sampleColor.g<.35)lit=vec3(1.,.015,.42);
    if(sampleColor.b>.55 && sampleColor.r<.4)lit+=vec3(.04,.15,.0)*sin(26.*f);
    result=mix(result,lit*(.18+mask*1.5),takeover*smoothstep(.185,.42,value));
   }
  }
 }
 fragColor=vec4(result,1.)*u.qt_Opacity;
}
