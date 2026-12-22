package com.bubblewashkingdom.ride;

import android.app.Activity;
import android.os.Build;
import android.os.Bundle;
import android.content.res.AssetManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceError;
import android.webkit.WebResourceResponse;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.window.OnBackInvokedDispatcher;
import android.widget.FrameLayout;
import android.widget.TextView;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/** Offline, isolated origin for the WebGL game. No network permission or JavaScript bridge. */
public final class KingdomActivity extends Activity {
    private static final String ORIGIN = "https://appassets.androidplatform.net/";
    private WebView page;
    private FrameLayout startup;
    private TextView startupLabel;
    private boolean failed;
    private int top, bottom, left, right;

    @Override protected void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        final Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams p = w.getAttributes();
            p.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30
                    ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
                    : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            w.setAttributes(p);
        }
        page = new WebView(this);
        page.setBackgroundColor(Color.rgb(25,31,99));
        page.setVerticalScrollBarEnabled(false);
        page.setHorizontalScrollBarEnabled(false);
        page.setOverScrollMode(View.OVER_SCROLL_NEVER);
        final WebSettings settings = page.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setSupportZoom(false);
        settings.setBlockNetworkLoads(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        page.setWebViewClient(new WebViewClient(){
            @Override public void onPageCommitVisible(WebView v, String url) {
                if (v == page && !failed && (ORIGIN+"index.html").equals(url)) {
                    android.util.Log.i("BubbleWash","Local page visible");
                    startup.setVisibility(View.GONE);
                }
            }
            @Override public void onReceivedError(WebView v, WebResourceRequest req, WebResourceError err) {
                if (v == page && req.isForMainFrame()) {
                    android.util.Log.e("BubbleWash", "Local page load failed ("+err.getErrorCode()+")");
                    offerRetry();
                }
            }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail detail) {
                // A closed renderer can no longer accept calls, including onPause().
                // Recreate only after a tap so repeated failures cannot cause a restart loop.
                if (v == page) {
                    android.util.Log.w("BubbleWash", "WebView renderer exited. Crash: "+detail.didCrash());
                    disposePage();
                    if(!isFinishing() && !isDestroyed()) offerRetry();
                }
                return true;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                return !req.getUrl().toString().equals(ORIGIN + "index.html");
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                String address = req.getUrl().toString();
                if (!address.startsWith(ORIGIN)) return missing();
                String file = address.substring(ORIGIN.length());
                if (!file.matches("(index[.]html|[a-z]+[.]js|art/[a-z]+[.](ttf|webp|png|mp4))")) return missing();
                String type = file.endsWith(".js") ? "application/javascript" :
                        file.endsWith(".webp") ? "image/webp" : file.endsWith(".png") ? "image/png" : file.endsWith(".ttf") ? "font/ttf" :
                        file.endsWith(".mp4") ? "video/mp4" : "text/html";
                try {
                    File own = replacement(file);
                    InputStream stream = own != null ? new FileInputStream(own)
                            : getAssets().open(file, AssetManager.ACCESS_STREAMING);
                    Map<String,String> headers = new HashMap<>();
                    int size = own != null ? (int) own.length() : stream.available();
                    int start = 0, end = size - 1;
                    boolean range = false;
                    // Chromium's media pipeline asks for seekable MP4 byte ranges.
                    if (type.equals("video/mp4")) {
                        headers.put("Accept-Ranges", "bytes");
                        String bytes = null;
                        for (Map.Entry<String,String> h : req.getRequestHeaders().entrySet()) {
                            if ("range".equalsIgnoreCase(h.getKey())) bytes = h.getValue();
                        }
                        if (bytes != null && bytes.matches("bytes=[0-9]{1,9}-[0-9]{0,9}")) {
                            String[] part = bytes.substring(6).split("-", -1);
                            start = Integer.parseInt(part[0]);
                            if (!part[1].isEmpty()) end = Math.min(end,Integer.parseInt(part[1]));
                            if (start > end) {
                                stream.close();
                                headers.put("Content-Range","bytes */" + size);
                                return new WebResourceResponse(type,null,416,"Range Not Satisfiable",headers,
                                        new ByteArrayInputStream(new byte[0]));
                            }
                            long remaining = start;
                            while (remaining > 0) {
                                long n = stream.skip(remaining);
                                if (n <= 0) { stream.close(); return missing(); }
                                remaining -= n;
                            }
                            range = true;
                            headers.put("Content-Range","bytes " + start + "-" + end + "/" + size);
                            if (end < size - 1) stream = new Slice(stream,end-start+1);
                        }
                    }
                    headers.put("Content-Length", Integer.toString(end-start+1));
                    headers.put("Cache-Control","no-store");
                    String charset = type.equals("text/html") || type.equals("application/javascript") ? "UTF-8" : null;
                    return new WebResourceResponse(type,charset,range ? 206 : 200,
                            range ? "Partial Content" : "OK",headers,stream);
                } catch (IOException e) { return missing(); }
            }
            @Override public void onPageFinished(WebView v, String url) {
                sendInsets();
            }
        });
        page.setOnApplyWindowInsetsListener((view,insets)->{
            top = bottom = left = right = 0;
            if (Build.VERSION.SDK_INT >= 28 && insets.getDisplayCutout()!=null) {
                android.view.DisplayCutout cutout = insets.getDisplayCutout();
                top = cutout.getSafeInsetTop();bottom = cutout.getSafeInsetBottom();
                left = cutout.getSafeInsetLeft();right = cutout.getSafeInsetRight();
            }
            if (Build.VERSION.SDK_INT>=30) {
                android.graphics.Insets h = insets.getInsets(WindowInsets.Type.mandatorySystemGestures());
                bottom = Math.max(bottom,h.bottom);
                top = Math.max(top,h.top);
            }
            if (Build.VERSION.SDK_INT>=31) {
                android.view.RoundedCorner corner = insets.getRoundedCorner(android.view.RoundedCorner.POSITION_TOP_RIGHT);
                if(corner!=null)top=Math.max(top,corner.getRadius()/2);
                corner = insets.getRoundedCorner(android.view.RoundedCorner.POSITION_BOTTOM_RIGHT);
                if(corner!=null)bottom=Math.max(bottom,corner.getRadius()/2);
            }
            sendInsets();
            return insets;
        });
        FrameLayout root = new FrameLayout(this);
        root.addView(page);
        startup = new FrameLayout(this);
        startup.setBackgroundColor(Color.rgb(25,31,99));
        startupLabel = new TextView(this);
        startupLabel.setTextColor(Color.rgb(255,245,224));
        startupLabel.setTextSize(20);
        startupLabel.setTypeface(Typeface.createFromAsset(getAssets(),"art/nunito.ttf"));
        startupLabel.setGravity(Gravity.CENTER);
        startupLabel.setText("Filling the washer…");
        startupLabel.setAlpha(0f);                       // only seen if the phone needs a moment
        startupLabel.animate().alpha(1f).setStartDelay(1400).setDuration(300);
        int unit = Math.round(16 * getResources().getDisplayMetrics().density);
        startupLabel.setPadding(unit,unit,unit,unit);
        Drawable icon = getDrawable(getApplicationInfo().icon);
        if (icon != null) {
            icon.setBounds(0,0,unit*6,unit*6);
            startupLabel.setCompoundDrawables(null,icon,null,null);
            startupLabel.setCompoundDrawablePadding(unit);
        }
        startup.addView(startupLabel,new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,FrameLayout.LayoutParams.WRAP_CONTENT,Gravity.CENTER));
        root.addView(startup);
        setContentView(root);
        hideBars();
        if (Build.VERSION.SDK_INT>=33)
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::gameBack);
        page.loadUrl(ORIGIN + "index.html");
    }
    /** A video put on the phone by hand is used in place of the one inside the app:
     *  Android/data/com.bubblewashkingdom.ride/files/videos/ with the name of the one it
     *  replaces: landing.mp4, whirlpool.mp4, turn.mp4, tunnel.mp4 or tube.mp4.
     *  Take the file away again and the app goes back to its own. */
    private File replacement(String file) {
        if (!file.endsWith(".mp4")) return null;
        File folder = getExternalFilesDir("videos");
        if (folder == null) return null;
        File own = new File(folder, file.substring("art/".length()));
        return own.isFile() && own.canRead() && own.length() > 0 && own.length() < Integer.MAX_VALUE ? own : null;
    }
    private void offerRetry() {
        failed = true;
        startupLabel.animate().cancel();
        startupLabel.setAlpha(1f);
        startupLabel.setText("The washer stopped.\nTap to try again.");
        startup.setOnClickListener(view -> { view.setEnabled(false); recreate(); });
        startup.setVisibility(View.VISIBLE);
    }
    private static final class Slice extends java.io.FilterInputStream {
        private int left;
        Slice(InputStream input,int count){super(input);left=count;}
        @Override public int available() throws IOException {return Math.min(left,super.available());}
        @Override public int read() throws IOException {
            if(left<=0)return -1;
            int n=super.read();if(n>=0)left--;return n;
        }
        @Override public int read(byte[] buf,int off,int n) throws IOException {
            if(n==0)return 0;
            if(left<=0)return -1;
            int read=super.read(buf,off,Math.min(left,n));if(read>0)left-=read;return read;
        }
    }
    private static WebResourceResponse missing(){
        return new WebResourceResponse("text/plain","UTF-8",404,"Not Found",new HashMap<>(),new ByteArrayInputStream(new byte[0]));
    }
    private void sendInsets(){
        if (page!=null) page.evaluateJavascript("window.safeFrame&&window.safeFrame("+
                top+","+right+","+bottom+","+left+")",null);
    }
    @SuppressWarnings("deprecation") private void hideBars(){
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c=getWindow().getInsetsController();
            if(c!=null){
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        } else getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|
                View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
    @Override public void onWindowFocusChanged(boolean focus){
        super.onWindowFocusChanged(focus);
        if(focus) hideBars();
    }
    private void gameBack(){
        if(page==null){finish();return;}
        page.evaluateJavascript("window.gameBack&&window.gameBack()",ret->{
            if(!"true".equals(ret))finish();
        });
    }
    @Override public void onBackPressed(){gameBack();}
    @Override protected void onPause(){
        if(page!=null){
            page.evaluateJavascript("window.gameBackground&&window.gameBackground()",null);
            page.onPause();
        }
        super.onPause();
    }
    @Override protected void onResume(){
        super.onResume();
        if(page!=null){page.onResume();hideBars();}
    }
    @Override protected void onDestroy(){
        disposePage();
        super.onDestroy();
    }
    private void disposePage(){
        if(page!=null){
            android.view.ViewParent parent=page.getParent();
            if(parent instanceof android.view.ViewGroup)((android.view.ViewGroup)parent).removeView(page);
            page.destroy();page=null;
        }
    }
}
