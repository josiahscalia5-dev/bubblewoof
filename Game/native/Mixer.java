package com.bubblewashkingdom.ride;

import java.util.ArrayList;
import java.util.Arrays;

/** PCM voices driven by the instrument envelopes from web/sound.js. */
final class Mixer {
    static final int RATE=44100;
    private static final int TAIL=(int)(RATE*(60.0/136/2)*1.52);
    private static final double TAU=Math.PI*2;
    private final float[] echo=new float[TAIL*2];
    private final ArrayList<Voice> voices=new ArrayList<>();
    private int position,remaining,random=771928;
    private double env;
    private static final double FAST=1-Math.exp(-1/(.004*RATE)),SLOW=1-Math.exp(-1/(.18*RATE));
    private static final class Voice {
        final int kind,attack,length,sweep;
        final double amp,tail,step,panL,panR,q;
        final boolean echo;
        double hz,phase,level,band,low,filter=0;
        int frame;
        Voice(float[] a,int p){
            kind=(int)a[p];frame=-Math.max(0,Math.round(a[p+1]*RATE));
            hz=a[p+2];length=Math.max(1,Math.round(a[p+4]*RATE));
            amp=a[p+5];attack=Math.max(1,Math.min((int)(length*.74),Math.round(a[p+6]*RATE)));
            echo=a[p+7]!=0;q=Math.max(.12,a[p+8]);
            double pan=Math.max(-1,Math.min(1,a[p+9]));
            panL=Math.cos((pan+1)*Math.PI*.25);panR=Math.sin((pan+1)*Math.PI*.25);
            sweep=kind==3?length:(int)(length*.84);
            step=Math.pow(a[p+3]/hz,1.0/Math.max(1,sweep));
            tail=Math.pow(.00006/Math.max(.00006,amp),1.0/Math.max(1,length-attack));
        }
    }
    void clear(){voices.clear();Arrays.fill(echo,0);position=remaining=0;env=0;}
    void load(float[] cmd,int start,int count){
        for(int p=start;p<start+count;p+=10){
            if(cmd[p]==0){clear();continue;}
            if(voices.size()>=160)voices.remove(0);
            voices.add(new Voice(cmd,p));
        }
    }
    boolean active(){return !voices.isEmpty()||remaining>0;}
    void mix(float[] out){
        Arrays.fill(out,0);
        int frames=out.length/2;
        for(int v=voices.size()-1;v>=0;v--){
            Voice a=voices.get(v);
            int offset=0;
            if(a.frame<0){offset=Math.min(-a.frame,frames);a.frame+=offset;}
            for(int i=offset;i<frames&&a.frame<a.length;i++,a.frame++){
                double wave;
                if(a.kind==3){
                    // State variable band-pass with the same sweeping cutoff and Q.
                    if((a.frame&15)==0)a.filter=Math.tan(Math.PI*Math.min(.43,a.hz/RATE));
                    random^=random<<13;random^=random>>>17;random^=random<<5;
                    double g=a.filter,d=1/a.q;
                    double band=(a.band+g*(random/2147483648.0-a.low))/(1+g*(g+d));
                    double low=a.low+g*band;
                    a.band=2*band-a.band;a.low=2*low-a.low;wave=band*d;
                }else{
                    wave=a.kind==2?1-4*Math.abs(a.phase-.5):Math.sin(TAU*a.phase);
                    a.phase+=a.hz/RATE;
                    if(a.phase>=1)a.phase-=1;
                }
                if(a.frame<a.sweep)a.hz*=a.step;
                a.level=a.frame< a.attack?a.amp*a.frame/a.attack:a.frame==a.attack?a.amp:a.level*a.tail;
                float l=(float)(wave*a.level*a.panL),r=(float)(wave*a.level*a.panR);
                out[i*2]+=l;out[i*2+1]+=r;
                if(a.echo){
                    // The caller drains the old delay slot before writing the next tap.
                    int j=(position+i)%TAIL*2;
                    echo[j]+=.16f*l;echo[j+1]+=.16f*r;
                    remaining=TAIL+frames;
                }
            }
            if(a.frame>=a.length)voices.remove(v);
        }
        position=(position+frames)%TAIL;
        remaining=Math.max(0,remaining-frames);
    }
    void render(float[] out,float[] delayed){
        for(int i=0;i<out.length/2;i++){
            int j=(position+i)%TAIL*2;
            delayed[i*2]=echo[j];delayed[i*2+1]=echo[j+1];echo[j]=echo[j+1]=0;
        }
        mix(out);
        for(int i=0;i<out.length;i+=2){
            double l=out[i]+delayed[i],r=out[i+1]+delayed[i+1];
            double peak=Math.max(Math.abs(l),Math.abs(r));
            env+=(peak-env)*(peak>env?FAST:SLOW);
            double gain=(env>.20?Math.pow(.20/env,.75):1)*1.26;
            out[i]=(float)Math.max(-.98,Math.min(.98,l*gain));
            out[i+1]=(float)Math.max(-.98,Math.min(.98,r*gain));
        }
    }
}
