package com.bubblewashkingdom.ride;

import android.app.Activity;
import android.content.SharedPreferences;
import android.content.res.AssetManager;
import android.content.res.AssetFileDescriptor;
import android.graphics.*;
import android.media.MediaPlayer;
import android.opengl.GLSurfaceView;
import android.opengl.GLUtils;
import android.opengl.GLES30;
import android.os.*;
import android.util.Log;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

/** Android OpenGL ES edition. Render-thread JS owns all game state. */
public final class KingdomActivity extends Activity implements GLSurfaceView.Renderer {
    static { System.loadLibrary("kingdom"); }
    private native long nativeOpen(AssetManager assets,double[] bounds);
    private native float[] nativeFrame(long engine,double time,double media);
    private native void nativeClose(long engine);
    private native void nativeSend(long engine,boolean size,double[] args);
    private static final String TAG="BWNative";
    private long engine;
    private final ArrayList<String> names=new ArrayList<>();
    private final Map<Integer,Bitmap> images=new HashMap<>();
    private SharedPreferences preferences;
    private GLSurfaceView field;
    private Overlay overlay;
    private TextureView video;
    private MediaPlayer player;
    private boolean prepared,started,showing,muted;
    private int best,mode=-1;
    private volatile double media=-1;
    private TextView status;
    private FrameLayout page;
    private volatile boolean error,exiting,background;
    private volatile int width,height,top,bottom,right,left;
    private int w,h;
    private long lastReport;
    private Soundtrack sound;

    @Override protected void onCreate(Bundle state){
        super.onCreate(state);
        Window window=getWindow();
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if(Build.VERSION.SDK_INT>=28){
            WindowManager.LayoutParams p=window.getAttributes();
            p.layoutInDisplayCutoutMode=Build.VERSION.SDK_INT>=30?
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS:
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            window.setAttributes(p);
        }
        try(BufferedReader in=new BufferedReader(new InputStreamReader(getAssets().open("textures.txt")))){
            String s;while((s=in.readLine())!=null)names.add(s);
        }catch(IOException e){throw new IllegalStateException(e);}
        preferences=getSharedPreferences("bubble_wash",0);
        best=preferences.getInt("best",0);muted=preferences.getBoolean("muted",false);
        sound=new Soundtrack();
        FrameLayout root=new FrameLayout(this);root.setBackgroundColor(0xff26112f);
        page=new FrameLayout(this);
        root.addView(page,new FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
        root.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            int gameWidth=Math.min(r-l,Math.round((b-t)*.76f));
            if(gameWidth<=0||gameWidth==page.getLayoutParams().width)return;
            page.setLayoutParams(new FrameLayout.LayoutParams(gameWidth,-1,Gravity.CENTER));
        });
        field=new GLSurfaceView(this);field.setEGLContextClientVersion(3);
        field.setEGLConfigChooser(8,8,8,0,24,0);
        field.setPreserveEGLContextOnPause(true);
        field.setRenderer(this);
        page.addView(field);
        video=new TextureView(this);video.setOpaque(false);video.setAlpha(0);
        video.setSurfaceTextureListener(new TextureView.SurfaceTextureListener(){
            public void onSurfaceTextureAvailable(SurfaceTexture s,int w,int h){prepareVideo(s);}
            public boolean onSurfaceTextureDestroyed(SurfaceTexture s){releaseVideo();return true;}
            public void onSurfaceTextureSizeChanged(SurfaceTexture s,int w,int h){fitVideo();}
            public void onSurfaceTextureUpdated(SurfaceTexture s){}
        });
        page.addView(video);
        overlay=new Overlay(this);page.addView(overlay);
        overlay.setOnTouchListener((v,event)->{
            int a=event.getActionMasked();
            if(a==MotionEvent.ACTION_DOWN||a==MotionEvent.ACTION_MOVE||a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_CANCEL)
                send(a==0?0:a==2?1:a==1?2:3,event.getX(),event.getY(),event.getEventTime());
            return true;
        });
        overlay.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            width=r-l;height=b-t;
            if(width<=0||height<=0)return;
            double scale=Math.min(1,Math.sqrt(1130000.0/(width*(double)height)));
            field.getHolder().setFixedSize((int)Math.round(width*scale),(int)Math.round(height*scale));
            resize();
        });
        root.setOnApplyWindowInsetsListener((v,insets)->{
            int a=0,b=0,c=0,d=0;
            if(Build.VERSION.SDK_INT>=28&&insets.getDisplayCutout()!=null){
                DisplayCutout cut=insets.getDisplayCutout();
                a=cut.getSafeInsetTop();b=cut.getSafeInsetRight();c=cut.getSafeInsetBottom();d=cut.getSafeInsetLeft();
            }
            if(Build.VERSION.SDK_INT>=30)c=Math.max(c,insets.getInsets(WindowInsets.Type.mandatorySystemGestures()).bottom);
            if(Build.VERSION.SDK_INT>=31){
                RoundedCorner corner=insets.getRoundedCorner(RoundedCorner.POSITION_TOP_RIGHT);
                if(corner!=null)a=Math.max(a,corner.getRadius()/3);
                corner=insets.getRoundedCorner(RoundedCorner.POSITION_BOTTOM_RIGHT);
                if(corner!=null)c=Math.max(c,corner.getRadius()/3);
            }
            top=a;right=b;bottom=c;left=d;resize();return insets;
        });
        status=new TextView(this);status.setBackgroundColor(0xff42174c);status.setGravity(Gravity.CENTER);
        status.setTextColor(0xffffefcb);status.setTypeface(Typeface.createFromAsset(getAssets(),"art/nunito.ttf"));
        status.setTextSize(19);status.setText("Filling the washer…");
        status.setCompoundDrawablesWithIntrinsicBounds(null,getDrawable(R.drawable.pip_foreground),null,null);
        status.setCompoundDrawablePadding(24);page.addView(status);
        setContentView(root);immersive();
        if(Build.VERSION.SDK_INT>=33)getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
            android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT,this::back);
    }
    private void immersive(){
        if(Build.VERSION.SDK_INT>=30){
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c=getWindow().getInsetsController();
            if(c!=null){c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);c.hide(WindowInsets.Type.systemBars());}
        }else getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|
            View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
    @Override public void onWindowFocusChanged(boolean on){super.onWindowFocusChanged(on);if(on)immersive();}
    private void back(){if(mode<=0)finish();else send(5,0,0,0);}
    @Override public void onBackPressed(){back();}
    private void send(int type,double x,double y,double t){
        field.queueEvent(()->{
            if(engine!=0&&!error)try{nativeSend(engine,false,new double[]{type,x,y,t});}catch(RuntimeException ex){failed(ex);}
        });
    }
    private double[] bounds(){return new double[]{width>0?width:w,height>0?height:h,w,h,best,muted?1:0,top,right,bottom,left};}
    private void resize(){
        field.queueEvent(()->{
            if(engine!=0&&!error)try{nativeSend(engine,true,bounds());}catch(RuntimeException ex){failed(ex);}
        });
    }
    private void prepareVideo(SurfaceTexture s){
        releaseVideo();
        player=new MediaPlayer();
        try(AssetFileDescriptor afd=getAssets().openFd("art/landing.mp4")){
            player.setDataSource(afd.getFileDescriptor(),afd.getStartOffset(),afd.getLength());
            Surface surface=new Surface(s);player.setSurface(surface);surface.release();
            player.setOnPreparedListener(p->{prepared=true;fitVideo();});
            player.setOnCompletionListener(p->{media=-2;started=false;});
            player.setOnErrorListener((p,what,extra)->{media=-3;prepared=false;return true;});
            player.prepareAsync();
        }catch(Exception ex){media=-3;Log.w(TAG,"Video unavailable",ex);}
    }
    private void releaseVideo(){
        if(player!=null){player.release();player=null;}
        prepared=started=false;media=-1;
    }
    private void fitVideo(){
        if(!prepared||video.getWidth()==0||video.getHeight()==0||player.getVideoWidth()==0)return;
        float ratio=player.getVideoWidth()*(float)video.getHeight()/(player.getVideoHeight()*video.getWidth());
        Matrix m=new Matrix();m.setScale(Math.max(1,ratio),Math.max(1,1/ratio),video.getWidth()*.5f,video.getHeight()*.5f);
        video.setTransform(m);
    }
    private void updateVideo(boolean show,boolean play){
        if(showing!=show){
            video.setAlpha(show?1:0);showing=show;
            if(!show&&prepared){player.pause();player.seekTo(0);media=-1;started=false;}
        }
        if(!show||!prepared||media==-2)return;
        player.setVolume(muted?0:1,muted?0:1);
        if(started!=play){if(play)player.start();else player.pause();started=play;}
        if(play)media=player.getCurrentPosition()*.001;
    }
    synchronized Bitmap texture(int id){
        Bitmap b=images.get(id);if(b!=null)return b;
        try(InputStream in=getAssets().open(names.get(id))){
            b=BitmapFactory.decodeStream(in);
            if(b==null)throw new IOException(names.get(id));
            images.put(id,b);return b;
        }catch(IOException e){throw new IllegalStateException(e);}
    }
    private void upload(int id){GLUtils.texImage2D(GLES30.GL_TEXTURE_2D,0,texture(id),0);}
    @Override public void onSurfaceCreated(GL10 unused,EGLConfig config){
        if(engine!=0){nativeClose(engine);engine=0;}
    }
    @Override public void onSurfaceChanged(GL10 unused,int width,int height){
        w=width;h=height;
        if(error||exiting)return;
        try{
            if(engine==0)engine=nativeOpen(getAssets(),bounds());
            else nativeSend(engine,true,bounds());
        }catch(RuntimeException e){failed(e);}
    }
    @Override public void onDrawFrame(GL10 unused){
        if(engine==0||error||exiting||background)return;
        try{
            long now=SystemClock.uptimeMillis();
            float[] f=nativeFrame(engine,now,media);
            if(f==null)return;
            if((int)f[0]==4&&now-lastReport>1500){
                Log.i(TAG,"Ride score="+(int)f[3]+" left="+f[4]+" x="+f[5]+" jump="+f[6]+" s="+f[7]);
                lastReport=now;
            }
            sound.accept(f);
            runOnUiThread(()->present(f));
        }catch(RuntimeException e){failed(e);}
    }
    private void present(float[] f){
        if(exiting||error||background)return;
        mode=(int)f[0];
        if(status.getVisibility()!=View.GONE)status.setVisibility(View.GONE);
        if(best!=(int)f[1]||muted!=(f[2]==0)){
            best=(int)f[1];muted=f[2]==0;
            preferences.edit().putInt("best",best).putBoolean("muted",muted).apply();
        }
        updateVideo(f[8]!=0,f[9]!=0);overlay.present(f);
    }
    void failed(Throwable e){
        if(error||exiting)return;
        error=true;Log.e(TAG,"Game error",e);
        runOnUiThread(()->{
            status.setVisibility(View.VISIBLE);status.setText("The washer stopped.\nTap to try again.");
            status.setOnClickListener(v->recreate());
        });
    }
    @Override protected void onResume(){
        super.onResume();background=false;field.onResume();immersive();
    }
    @Override protected void onPause(){
        background=true;
        if(prepared&&started){player.pause();started=false;}
        sound.pause();
        send(4,0,0,0);field.onPause();
        super.onPause();
    }
    @Override protected void onDestroy(){
        exiting=true;
        releaseVideo();sound.close();
        field.queueEvent(()->{if(engine!=0){nativeClose(engine);engine=0;}});
        super.onDestroy();
    }
}
