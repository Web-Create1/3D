// minimal z-buffer rasterizer: in: W H N, then N x (x0 y0 z0 x1 y1 z1 x2 y2 z2) float32 in pixel space (z larger = nearer)
// out: depth float32[W*H], id int32[W*H] (-1 = background)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); int W,H,N; fread(&W,4,1,f); fread(&H,4,1,f); fread(&N,4,1,f);
  float*t=malloc(sizeof(float)*9*N); fread(t,4,9*N,f); fclose(f);
  float*zb=malloc(sizeof(float)*W*H); int*id=malloc(sizeof(int)*W*H);
  for(int i=0;i<W*H;i++){zb[i]=-1e30f; id[i]=-1;}
  for(int k=0;k<N;k++){
    float*p=t+9*k; float x0=p[0],y0=p[1],z0=p[2],x1=p[3],y1=p[4],z1=p[5],x2=p[6],y2=p[7],z2=p[8];
    float area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(area)<1e-9f) continue;
    int minx=(int)floorf(fminf(x0,fminf(x1,x2))), maxx=(int)ceilf(fmaxf(x0,fmaxf(x1,x2)));
    int miny=(int)floorf(fminf(y0,fminf(y1,y2))), maxy=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));
    if(minx<0)minx=0; if(miny<0)miny=0; if(maxx>W-1)maxx=W-1; if(maxy>H-1)maxy=H-1;
    float ia=1.0f/area;
    for(int y=miny;y<=maxy;y++) for(int x=minx;x<=maxx;x++){
      float px=x+0.5f, py=y+0.5f;
      float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))*ia;
      float w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))*ia;
      float w2=1.0f-w0-w1;
      if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f) continue;
      float z=w0*z0+w1*z1+w2*z2; int o=y*W+x;
      if(z>zb[o]){zb[o]=z; id[o]=k;}
    }
  }
  FILE*g=fopen(argv[2],"wb"); fwrite(zb,4,W*H,g); fwrite(id,4,W*H,g); fclose(g); return 0;
}
