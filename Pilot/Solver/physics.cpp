// Forward model for local line search. All accepted times are re-run with the unmodified Godot pack.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include <array>
#include <cstring>
#include <cstdio>
using std::min; using std::max;
#define API extern "C" __declspec(dllexport)
constexpr double dt=1./120.;
static double len,inv;
static int num;
static std::vector<float> track;
constexpr int states=13;
constexpr int nref=12;
inline double clamp(double a,double b,double c){return std::min(c,std::max(b,a));}
inline double mix(double a,double b,double c){return a+(b-a)*c;}
inline double sig(double a){return a>0?1:a<0?-1:0;}
inline double sat(double a){return clamp(a,0.,1.);}
inline double smooth(double a,double b,double x){double u=sat((x-a)/(b-a));return u*u*(3.-2.*u);}
inline double coeff(double h){return 1.-std::exp(-dt*h);}
const double GEAR[]={0.,30.6,43.6,55.3,67.95,80.6,92.4,105.2};
struct State {double s,x,v,h,y,w,g,b,slide,slip,e,gear,shift;};
struct Keys {double g,b,u,hand,boost;};
struct Target {double s,x,v,h,y,cmd,g,b,hand,boost,ev,t;};
struct Observed {double curve,grade,cap,command,ax,rate,deploy,brim;};
struct Controls {double grip,pace,k1,k2,k3,gaslead,brlead,steerlead,feedback,extra,assisted,boostlead;};
API void init(int n,double l,float* values){
 num=n;len=l;inv=n/l;track.assign(values,values+11*n);
}
static inline double indexAt(double s){if(s>=len||s<0)s-=floor(s/len)*len;return s*inv;}
static inline double curvature(double s){return track[((int)indexAt(s)%num)*11+10];}
static inline float grade(double s){
 double u=indexAt(s);int i=(int)u;double f=u-i;
 const float* a=track.data()+11*(i%num);const float* b=track.data()+11*((i+1)%num);
 float x=(float)mix(a[3],b[3],f),y=(float)mix(a[4],b[4],f),z=(float)mix(a[5],b[5],f);
 return y/std::sqrt(x*x+y*y+z*z);
}
static inline double rack(double w,double u){
 double lambda=(u*w<0)?15.7:(fabs(u)>.08?9.7:13.2);
 return mix(w,u,coeff(lambda));
}
static inline double command(double w,double speed,double v,double h,double x,double a,double kap,bool assist){
 double angular=min(kap*1.11,min(.86+speed*.0047,speed*.119));
 double lat=clamp((speed-3.)/15.,0.,1.);
 double ease=1.-smooth(.05,.82,fabs(w));
 double corr=-h*.62*ease*lat;
 if (assist&&v>2.){
  double center=clamp(-x*.009,-.043,.043)*(.4+.6*clamp(speed/31.,0.,1.));
  corr=a*(.23+.37*ease)+(-h*2.94+center)*(.27+.73*ease)*lat;
 }
 return w*angular*(v>0?1.:-1.)+corr;
}
static inline State forward(State d,Keys keys,Observed &obs,bool assist){
 double speed=fabs(d.v),k=curvature(d.s),slope=grade(d.s);
 double v0=d.v; d.shift=max(0.,d.shift-dt);
 d.g=mix(d.g,keys.g,coeff(keys.g>d.g?15.:21.));
 d.b=mix(d.b,keys.b,coeff(19.));
 bool hand=keys.hand>.5;
 bool boost=keys.boost>.5&&d.g>.34&&d.e>.004&&d.v>4.&&!hand&&d.b<.12;
 if(boost)d.e=max(0.,d.e-.099*dt);
 else d.e=min(1.,d.e+dt*(.005+.117*d.b+.010*(1.-d.g))*min(1.,speed*.06));
 int gear=(int)d.gear;
 if(d.shift<=0.){
  if(gear<7&&speed/GEAR[gear]>.985){d.gear+=1.;d.shift=.093;}
  else if(gear>1&&speed<GEAR[gear-1]*.765){d.gear-=1.;d.shift=.079;}
 }
 double e=min(11.3+.0011*v0*v0+(boost?1.24:0.),(boost?601.:478.)/max(speed,13.));
 double a=e*d.g*(d.shift>.024?.35:1.)-(15.7+.00056*v0*v0)*d.b;
 if(speed>.14)a-=.00056*v0*v0+.34+.007*speed+(1.-d.g)*1.05+slope*9.81;
 if(hand)a-=(v0>0?6.55:-4.);
 if(fabs(d.x)>5.55)a-=sig(v0)*(1.+.03*speed);
 a-=sig(v0)*d.slide*speed*.14;
 d.v=clamp(v0+a*dt,0.,101.);
 d.w=rack(d.w,keys.u);
 double cap=min(1.07,(13.15+.00146*speed*speed)*(1.-.235*d.b-.17*(fabs(d.x)>5.72))/max(speed,4.));
 double aim=(.33*k+.67*curvature(d.s+clamp(speed*.22,1.5,15.)))*d.v;
 double cmd=clamp(command(d.w,speed,d.v,d.h,d.x,aim,cap,assist),-cap,cap);
 if(hand&&speed>8.)d.slide=min(1.,d.slide+dt*3.3);
 else d.slide=max(0.,d.slide-dt*2.25);
 d.y=mix(d.y,cmd,coeff(mix(12.,5.,d.slide)));
 double sp=d.v*std::cos(d.h)/max(.61,1.-k*d.x);
 double dx=d.v*std::sin(d.h);
 if(speed>.07)d.h=clamp(d.h+dt*(d.y-k*sp),-.93,.93);
 else d.h=sig(d.h)*max(0.,fabs(d.h)-dt*.52);
 double drift=d.w*d.slide*clamp(speed*.013,0.,.39)+d.y*speed*.0026;
 d.slip=mix(d.slip,drift,coeff(6.6));
 d.s+=dt*sp;d.x+=dt*dx;
 obs={k,slope,cap,cmd,a,sp,double(boost),5.91-min(.93,std::abs(std::sin(d.h+d.slip))*1.45)-fabs(d.x)};
 return d;
}
// Uniformly resampled reference in road distance. Consecutive target rows are 0.20m apart.
inline Target at(double s,const Target* ref,int n,double di){
 double idx=clamp((s-ref[0].s)*di,0.,n-1.000001);
 int j=(int)idx;double w=idx-j;
 Target val;const double* a=(const double*)&ref[j];const double* b=a+nref;
 double* p=(double*)&val;
 for(int e=0;e<nref;e++)p[e]=mix(a[e],b[e],w);return val;
}
inline double solve_turn(const State &d,double desired,double cap,double aim,bool assist){
 double w=d.w,speed=d.v;
 double low=-1.,hi=1.;
 double angular=min(cap*1.11,min(.86+speed*.0047,speed*.119));
 double guess=clamp(desired/max(angular,.001),-1.,1.);
 double val=command(guess,speed,speed,d.h,d.x,aim,cap,assist);
 if(!assist&&fabs(guess)>.821){
  double change=guess-w;
  return clamp(w+change/coeff((guess-w)*w<0?15.7:9.7),-1.,1.);
 }
 for(int it=0;it<18;it++){
  double u=.5*(hi+low);
  if(command(rack(w,u),speed,speed,d.h,d.x,aim,cap,assist)>desired)hi=u;else low=u;
 }
 return (hi+low)*.5;
}
inline Keys chase(State const &d,Target const *ref,int n,double di,Controls const &p,double &counter, double &manual){
 double v=d.v,s=d.s;
 Target r=at(s,ref,n,di),eng=at(s+v*p.gaslead,ref,n,di),br=at(s+v*p.brlead,ref,n,di),st=at(s+v*p.steerlead,ref,n,di);
 double k=curvature(s);
 double want_v=r.v*p.pace;
 double dv=want_v-v;
 double gas=sat(eng.g+min(0.,dv)*p.feedback+max(0.,dv)*p.feedback*.75);
 double brake=sat(br.b-max(0.,dv)*p.feedback*.48-min(0.,dv)*p.feedback*.42);
 if(s<20&&ref[0].s<.01){gas=1.;brake=0.;}
 double energy=at(s+v*p.boostlead,ref,n,di).boost;
 bool on=energy>.51;
 if(energy>.025&&energy<.975){counter+=energy;on=counter>=.5;counter-=on;}
 double cap=min(1.07,(13.15+.00146*v*v)*(1.-.235*d.b-.17*(fabs(d.x)>5.72))/max(v,4.));
 double aim=(.33*k+.67*curvature(d.s+clamp(v*.22,1.5,15.)))*v;
 double ff=st.cmd*(v/max(8.,st.v));
 double des=ff-p.k1*(d.x-r.x)/max(10.,v)-p.k2*(d.h-r.h)-p.k3*(d.y-r.y);
 double u=solve_turn(d,clamp(des,-cap,cap),cap,aim,p.assisted>.5);
 double h=at(s+p.extra*v,ref,n,di).hand;
 bool hand=(h>.5);
 if(h>.005&&h<.995){manual+=h;hand=manual>=.5;manual-=hand;}
 return {gas,brake,u,hand?1.:0.,on?1.:0.};
}
API int simulate(State* hist,Keys* keys,Observed* measures,int count,double finish,int assist){
 for(int i=0;i<count;i++){
  hist[i+1]=forward(hist[i],keys[i],measures[i],assist!=0);
  if(hist[i+1].s>=finish)return i+1;
 }return count;
}
API int follow(State* hist,Keys* keys,Observed* measures,int count,double finish,Target* refs,int n,double di,Controls* p){
 double counter=0.,manual=0.;
 for(int i=0;i<count;i++){
  keys[i]=chase(hist[i],refs,n,di,*p,counter,manual);
  hist[i+1]=forward(hist[i],keys[i],measures[i],p->assisted>.5);
  if(hist[i+1].s>=finish||measures[i].brim<-2.)return i+1;
 }return count;
}
