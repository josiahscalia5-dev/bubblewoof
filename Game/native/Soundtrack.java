package com.bubblewashkingdom.ride;

import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioTrack;
import android.os.Process;
import android.util.Log;

/** The render thread only queues notes. Audio writes never block the UI or GL. */
final class Soundtrack implements Runnable {
    private final Mixer mixer=new Mixer();
    private Thread thread;
    private boolean stopped,flush,disabled;
    synchronized void accept(float[] data){
        if(stopped||disabled)return;
        if(data[2]==0||data[0]==5){pause();return;}
        if(data[10]==0)return;
        mixer.load(data,11,(int)data[10]);
        if(!mixer.active()&&thread==null)return;
        if(thread==null){
            thread=new Thread(this,"Bubble Wash music");
            thread.start();
        }
        notifyAll();
    }
    synchronized void pause(){
        if(thread==null||flush)return;
        mixer.clear();flush=true;notifyAll();
    }
    synchronized void close(){stopped=true;notifyAll();}
    @Override public void run(){
        Process.setThreadPriority(Process.THREAD_PRIORITY_AUDIO);
        AudioTrack track=null;
        try{
            int rate=Mixer.RATE,channel=AudioFormat.CHANNEL_OUT_STEREO,fmt=AudioFormat.ENCODING_PCM_FLOAT;
            track=new AudioTrack.Builder()
                .setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_GAME)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
                .setAudioFormat(new AudioFormat.Builder().setEncoding(fmt).setSampleRate(rate)
                    .setChannelMask(channel).build())
                .setTransferMode(AudioTrack.MODE_STREAM)
                .setBufferSizeInBytes(Math.max(AudioTrack.getMinBufferSize(rate,channel,fmt),8192)).build();
            float[] out=new float[512],delay=new float[512];
            boolean playing=false;
            for(;;){
                boolean reset,active;
                synchronized(this){
                    while(!stopped&&!flush&&!mixer.active()&&!playing)wait();
                    if(stopped)break;
                    reset=flush;flush=false;active=mixer.active();
                    if(active)mixer.render(out,delay);
                }
                if(reset){track.pause();track.flush();playing=false;}
                if(!active){
                    if(playing){track.stop();playing=false;}
                    continue;
                }
                if(!playing){track.play();playing=true;}
                int pos=0;
                while(pos<out.length){
                    int n=track.write(out,pos,out.length-pos,AudioTrack.WRITE_BLOCKING);
                    if(n<=0)throw new IllegalStateException("AudioTrack write "+n);
                    pos+=n;
                }
            }
        }catch(Exception ex){
            Log.w("BWNative","Audio output unavailable",ex);
            synchronized(this){disabled=true;}
        }finally{if(track!=null)track.release();}
    }
}
