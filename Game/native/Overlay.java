package com.bubblewashkingdom.ride;

import android.graphics.*;
import android.view.*;
import java.util.HashMap;

/** Replays the very small Canvas 2D vocabulary used by the menus and HUD. */
final class Overlay extends View {
    private final KingdomActivity owner;
    private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
    private final Path path=new Path();
    private final Rect src=new Rect();
    private final RectF dst=new RectF();
    private final PorterDuffXfermode add=new PorterDuffXfermode(PorterDuff.Mode.ADD);
    private final HashMap<Integer,DashPathEffect> dashes=new HashMap<>();
    private final Paint.FontMetrics metrics=new Paint.FontMetrics();
    private final char[] chars=new char[256];
    private float[] data;
    private int pos;
    Overlay(KingdomActivity a){
        super(a);
        owner=a;
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setTypeface(Typeface.createFromAsset(a.getAssets(),"art/nunito.ttf"));
        paint.setTextAlign(Paint.Align.CENTER);
        setFocusable(true);
        setFocusableInTouchMode(true);
        setContentDescription("Bubble Wash Kingdom. Swipe sideways to steer and up to jump.");
    }
    void present(float[] values){data=values;invalidate();}
    private float f(){return data[pos++];}
    private int i(){return (int)f();}
    private int color(){return (i()<<16)|i();}
    private void brush(){
        float alpha=f();
        paint.setXfermode(i()==1?add:null);
        float line=f();
        paint.setStyle(line==0?Paint.Style.FILL:Paint.Style.STROKE);
        paint.setStrokeWidth(line);
        paint.setStrokeCap(i()!=0?Paint.Cap.ROUND:Paint.Cap.BUTT);
        float on=f(),off=f();
        if(line>0&&on>0){
            int key=Math.round(100*on)*1024+Math.round(100*off);
            DashPathEffect dash=dashes.get(key);
            if(dash==null){dash=new DashPathEffect(new float[]{on,off},0);dashes.put(key,dash);}
            paint.setPathEffect(dash);
        }else paint.setPathEffect(null);
        float blur=f(),offset=f();
        int shade=color();
        if(blur>0)paint.setShadowLayer(blur*.60f,0,offset,shade);
        else paint.clearShadowLayer();
        int gradient=i();
        if(gradient==0){
            paint.setShader(null);paint.setColor(color());
            paint.setAlpha(Math.max(0,Math.min(255,Math.round(paint.getAlpha()*alpha))));
        }else{
            float x=f(),y=f(),r=f(),h=gradient==1?f():0;
            int n=i();
            int[] colors=new int[n];float[] stops=new float[n];
            for(int j=0;j<n;j++){stops[j]=f();colors[j]=color();}
            paint.setColor(Color.WHITE);
            paint.setAlpha(Math.max(0,Math.min(255,Math.round(255*alpha))));
            paint.setShader(gradient==1
                ? new LinearGradient(x,y,r,h,colors,stops,Shader.TileMode.CLAMP)
                : new RadialGradient(x,y,Math.max(.001f,r),colors,stops,Shader.TileMode.CLAMP));
        }
    }
    private static float deg(float a){return (float)Math.toDegrees(a);}
    protected void onDraw(Canvas c){
        if(data==null)return;
        final int checkpoint=c.save();
        try {
            pos=11+(int)data[10];
            float scale=getWidth()/400f;
            c.scale(scale,scale);
            while(pos<data.length){
                switch(i()){
                    case 1:c.save();break;
                    case 2:c.restore();break;
                    case 3:c.translate(f(),f());break;
                    case 4:c.rotate(deg(f()));break;
                    case 5:c.scale(f(),f());break;
                    case 6:path.rewind();break;
                    case 7:path.close();break;
                    case 8:path.moveTo(f(),f());break;
                    case 9:path.lineTo(f(),f());break;
                    case 10:path.quadTo(f(),f(),f(),f());break;
                    case 11:path.cubicTo(f(),f(),f(),f(),f(),f());break;
                    case 12:{
                        float x=f(),y=f(),r=f(),a=deg(f()),arc=deg(f())-a;
                        if(arc>=359.999f)path.addCircle(x,y,r,Path.Direction.CW);
                        else path.arcTo(x-r,y-r,x+r,y+r,a,arc,true);
                        break;
                    }
                    case 13:brush();c.drawPath(path,paint);break;
                    case 14:{
                        float x=f(),y=f(),w=f(),h=f();brush();c.drawRect(x,y,x+w,y+h,paint);break;
                    }
                    case 15:{
                        Bitmap b=owner.texture(i());
                        float alpha=f(),sx=f(),sy=f(),sw=f(),sh=f();
                        float x=f(),y=f(),w=f(),h=f();
                        src.set(Math.max(0,Math.round(sx)),Math.max(0,Math.round(sy)),
                            Math.min(b.getWidth(),Math.round(sx+sw)),Math.min(b.getHeight(),Math.round(sy+sh)));
                        dst.set(x,y,x+w,y+h);
                        paint.clearShadowLayer();paint.setXfermode(null);paint.setShader(null);
                        paint.setAlpha(Math.max(0,Math.min(255,Math.round(255*alpha))));
                        c.drawBitmap(b,src,dst,paint);break;
                    }
                    case 16:{
                        float x=f(),y=f(),size=f();int n=i();
                        for(int j=0;j<n;j++)chars[j]=(char)i();
                        brush();paint.setTextSize(size);
                        paint.getFontMetrics(metrics);
                        c.drawText(chars,0,n,x,y-(metrics.ascent+metrics.descent)*.5f,paint);
                        break;
                    }
                    default:throw new IllegalStateException("Bad drawing operation at "+(pos-1));
                }
            }
        } catch(RuntimeException bad){owner.failed(bad);}
        finally {c.restoreToCount(checkpoint);}
    }
}
