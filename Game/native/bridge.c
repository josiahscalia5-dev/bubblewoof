// Native adapter for the small, fixed set of WebGL 2 calls used by Bubble Wash.
// Only the APK's own bundled JS is evaluated. No URLs or user scripts.
#include <jni.h>
#include <GLES3/gl3.h>
#include <android/log.h>
#include <android/asset_manager_jni.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "quickjs.h"

#define LOG(...) __android_log_print(ANDROID_LOG_INFO,"BWNative",__VA_ARGS__)
#define JNI(name) Java_com_bubblewashkingdom_ride_KingdomActivity_##name

typedef struct {
    JSRuntime* rt;
    JSContext* ctx;
    JSValue tick, input, resize;
    JNIEnv* env;
    jobject self;
    jmethodID upload;
} Game;

static JSValue logLine(JSContext *ctx,JSValueConst self,int n,JSValueConst *args) {
    for(int i=0;i<n;i++){
        const char *s=JS_ToCString(ctx,args[i]);
        if(s){LOG("%s",s); JS_FreeCString(ctx,s);}
    }
    return JS_UNDEFINED;
}
static void fail(JNIEnv *e,const char *err){
    LOG("ERROR %s",err);
    if(!(*e)->ExceptionCheck(e)) (*e)->ThrowNew(e,(*e)->FindClass(e,"java/lang/IllegalStateException"),err);
}
static int check(Game *game, JSValue v){
    if(!JS_IsException(v))return 1;
    JSContext *ctx=game->ctx;
    JSValue why=JS_GetException(ctx), stack=JS_GetPropertyStr(ctx,why,"stack");
    const char *line=JS_ToCString(ctx,why),*trace=JS_ToCString(ctx,stack);
    if(trace)LOG("%s",trace);
    fail(game->env,line?line:"JavaScript failed");
    JS_FreeCString(ctx,line);JS_FreeCString(ctx,trace);
    JS_FreeValue(ctx,stack);JS_FreeValue(ctx,why);
    return 0;
}
static int jobs(Game *game){
    JSContext* ctx;
    int n;
    while((n=JS_ExecutePendingJob(game->rt,&ctx))>0){}
    return n>=0 || check(game,JS_EXCEPTION);
}
static uint8_t* typed(JSContext* ctx,JSValueConst a,size_t *size, size_t *unit){
    size_t off,total;
    JSValue buf=JS_GetTypedArrayBuffer(ctx,a,&off,size,unit);
    if(JS_IsException(buf))return NULL;
    uint8_t* data=JS_GetArrayBuffer(ctx,&total,buf);
    JS_FreeValue(ctx,buf);
    if(!data || off>total || *size>total-off){
        JS_ThrowRangeError(ctx,"Invalid array view");return NULL;
    }
    return data+off; // The typed array remains rooted by its caller.
}
static int integer(JSContext *ctx,JSValueConst a){
    int32_t x=0;
    if(JS_IsBool(a))return JS_ToBool(ctx,a);
    JS_ToInt32(ctx,&x,a);return x;
}
static float real(JSContext *ctx,JSValueConst a){
    double x=0;
    JS_ToFloat64(ctx,&x,a);return (float)x;
}
#define I(i) integer(ctx,a[i])
#define F(i) real(ctx,a[i])
#define N(v) JS_NewInt32(ctx,(int32_t)(v))
#define COMMANDS(M) \
    M(activeTexture,1) M(attachShader,2) M(bindBuffer,2) M(bindTexture,2) \
    M(bindVertexArray,1) M(blendFunc,2) M(bufferData,3) M(clear,1) M(clearColor,4) \
    M(compileShader,1) M(createBuffer,0) M(createProgram,0) M(createShader,1) \
    M(createTexture,0) M(createVertexArray,0) M(deleteShader,1) M(depthFunc,1) \
    M(depthMask,1) M(disable,1) M(drawElements,4) M(drawElementsInstanced,5) \
    M(enable,1) M(enableVertexAttribArray,1) M(generateMipmap,1) M(getProgramInfoLog,1) \
    M(getProgramParameter,2) M(getShaderInfoLog,1) M(getShaderParameter,2) \
    M(getUniformLocation,2) M(linkProgram,1) M(pixelStorei,2) M(shaderSource,2) \
    M(texImage2D,6) M(texParameteri,3) M(uniform1f,2) M(uniform1i,2) M(uniform2f,3) \
    M(uniform2fv,2) M(uniform3fv,2) M(uniform4fv,2) M(useProgram,1) M(vertexAttribDivisor,2) \
    M(vertexAttribPointer,6) M(viewport,4) M(deleteBuffer,1) M(deleteVertexArray,1)
#define DEFINE(name,count) OP_##name,
enum { COMMANDS(DEFINE) };

static JSValue glcommand(JSContext *ctx,JSValueConst self,int argc,JSValueConst *a,int op){
    GLuint id=0;GLint val=0;
    switch(op){
    case OP_activeTexture:glActiveTexture(I(0));break;
    case OP_attachShader:glAttachShader(I(0),I(1));break;
    case OP_bindBuffer:glBindBuffer(I(0),I(1));break;
    case OP_bindTexture:glBindTexture(I(0),I(1));break;
    case OP_bindVertexArray:glBindVertexArray(I(0));break;
    case OP_blendFunc:glBlendFunc(I(0),I(1));break;
    case OP_bufferData:{
        size_t size,unit;
        uint8_t *p=typed(ctx,a[1],&size,&unit);
        if(!p)return JS_EXCEPTION;
        size_t start=argc>=4?(size_t)I(3):0;
        size_t len=argc>=5?(size_t)I(4):size/unit-start;
        if(start>size/unit||len>size/unit-start)return JS_ThrowRangeError(ctx,"Buffer size");
        glBufferData(I(0),len*unit,p+start*unit,I(2));break;
    }
    case OP_clear:glClear(I(0));break;
    case OP_clearColor:glClearColor(F(0),F(1),F(2),F(3));break;
    case OP_compileShader:glCompileShader(I(0));break;
    case OP_createBuffer:glGenBuffers(1,&id);return N(id);
    case OP_createProgram:return N(glCreateProgram());
    case OP_createShader:return N(glCreateShader(I(0)));
    case OP_createTexture:glGenTextures(1,&id);return N(id);
    case OP_createVertexArray:glGenVertexArrays(1,&id);return N(id);
    case OP_deleteShader:glDeleteShader(I(0));break;
    case OP_deleteVertexArray:id=I(0);glDeleteVertexArrays(1,&id);break;
    case OP_deleteBuffer:id=I(0);glDeleteBuffers(1,&id);break;
    case OP_depthFunc:glDepthFunc(I(0));break;
    case OP_depthMask:glDepthMask(I(0));break;
    case OP_disable:glDisable(I(0));break;
    case OP_drawElements:glDrawElements(I(0),I(1),I(2),(void*)(uintptr_t)I(3));break;
    case OP_drawElementsInstanced:glDrawElementsInstanced(I(0),I(1),I(2),(void*)(uintptr_t)I(3),I(4));break;
    case OP_enable:glEnable(I(0));break;
    case OP_enableVertexAttribArray:glEnableVertexAttribArray(I(0));break;
    case OP_generateMipmap:glGenerateMipmap(I(0));break;
    case OP_getProgramInfoLog:case OP_getShaderInfoLog:{
        char buf[3072]={0};
        if(op==OP_getProgramInfoLog)glGetProgramInfoLog(I(0),sizeof(buf),NULL,buf);
        else glGetShaderInfoLog(I(0),sizeof(buf),NULL,buf);
        return JS_NewString(ctx,buf);
    }
    case OP_getProgramParameter:glGetProgramiv(I(0),I(1),&val);return N(val);
    case OP_getShaderParameter:glGetShaderiv(I(0),I(1),&val);return N(val);
    case OP_getUniformLocation:case OP_shaderSource:{
        const char *s=JS_ToCString(ctx,a[1]);
        if(!s)return JS_EXCEPTION;
        if(op==OP_getUniformLocation)val=glGetUniformLocation(I(0),s);
        else glShaderSource(I(0),1,&s,NULL);
        JS_FreeCString(ctx,s);return N(val);
    }
    case OP_linkProgram:glLinkProgram(I(0));break;
    case OP_pixelStorei:if(I(1))return JS_ThrowTypeError(ctx,"Only raw texture uploads are supported");break;
    case OP_texImage2D:{
        Game *game=JS_GetContextOpaque(ctx);
        JSValue index=JS_GetPropertyStr(ctx,a[5],"index");
        JNIEnv *e=game->env;
        (*e)->CallVoidMethod(e,game->self,game->upload,integer(ctx,index));
        JS_FreeValue(ctx,index);
        if((*e)->ExceptionCheck(e))return JS_ThrowInternalError(ctx,"Texture load error");
        break;
    }
    case OP_texParameteri:glTexParameteri(I(0),I(1),I(2));break;
    case OP_uniform1f:glUniform1f(I(0),F(1));break;
    case OP_uniform1i:glUniform1i(I(0),I(1));break;
    case OP_uniform2f:glUniform2f(I(0),F(1),F(2));break;
    case OP_uniform3fv:{
        float p[3];
        for(int i=0;i<3;i++){
            JSValue v=JS_GetPropertyUint32(ctx,a[1],i);p[i]=real(ctx,v);JS_FreeValue(ctx,v);
        }
        glUniform3fv(I(0),1,p);break;
    }
    case OP_uniform2fv:case OP_uniform4fv:{
        size_t size,unit;float *p=(float*)typed(ctx,a[1],&size,&unit);
        if(!p)return JS_EXCEPTION;
        if(unit!=4)return JS_ThrowTypeError(ctx,"Expected float array");
        if(op==OP_uniform2fv)glUniform2fv(I(0),size/8,p);else glUniform4fv(I(0),size/16,p);
        break;
    }
    case OP_useProgram:glUseProgram(I(0));break;
    case OP_vertexAttribDivisor:glVertexAttribDivisor(I(0),I(1));break;
    case OP_vertexAttribPointer:glVertexAttribPointer(I(0),I(1),I(2),I(3),I(4),(void*)(uintptr_t)I(5));break;
    case OP_viewport:glViewport(I(0),I(1),I(2),I(3));break;
    }
    return JS_UNDEFINED;
}

static void globals(Game *game,JSValue root){
    JSContext *ctx=game->ctx;
    JSValue gl=JS_NewObject(ctx);
    #define FN(name,count) JS_SetPropertyStr(ctx,gl,#name,JS_NewCFunctionMagic(ctx,glcommand,#name,count,JS_CFUNC_generic_magic,OP_##name));
    COMMANDS(FN)
    #define K(key) JS_SetPropertyStr(ctx,gl,#key,N(GL_##key));
    K(ARRAY_BUFFER) K(BLEND) K(CLAMP_TO_EDGE) K(COLOR_BUFFER_BIT) K(COMPILE_STATUS)
    K(CULL_FACE) K(DEPTH_BUFFER_BIT) K(DEPTH_TEST) K(DYNAMIC_DRAW) K(ELEMENT_ARRAY_BUFFER)
    K(FLOAT) K(FRAGMENT_SHADER) K(LEQUAL) K(LINEAR) K(LINEAR_MIPMAP_LINEAR) K(LINK_STATUS)
    K(ONE) K(ONE_MINUS_SRC_ALPHA) K(REPEAT) K(RGBA) K(RGBA8) K(SRC_ALPHA) K(STATIC_DRAW)
    K(TEXTURE0) K(TEXTURE_2D) K(TEXTURE_MAG_FILTER) K(TEXTURE_MIN_FILTER) K(TEXTURE_WRAP_S)
    K(TEXTURE_WRAP_T) K(TRIANGLES) K(UNSIGNED_BYTE) K(UNSIGNED_INT) K(UNSIGNED_SHORT) K(VERTEX_SHADER)
    JS_SetPropertyStr(ctx,gl,"UNPACK_FLIP_Y_WEBGL",N(0x9240));
    JS_SetPropertyStr(ctx,gl,"UNPACK_PREMULTIPLY_ALPHA_WEBGL",N(0x9241));
    JS_SetPropertyStr(ctx,root,"nativeGL",gl);
    JS_SetPropertyStr(ctx,root,"nativeLog",JS_NewCFunction(ctx,logLine,"nativeLog",1));
}
static void drop(Game *g) {
    if(!g)return;
    if(g->ctx){
        JS_FreeValue(g->ctx,g->tick);JS_FreeValue(g->ctx,g->input);JS_FreeValue(g->ctx,g->resize);
        JS_FreeContext(g->ctx);
    }
    if(g->rt)JS_FreeRuntime(g->rt);
    free(g);
}
JNIEXPORT void JNICALL JNI(nativeClose)(JNIEnv *e,jobject obj,jlong handle){
    drop((Game*)(uintptr_t)handle);
}
static int invoke(Game* g,JSValue fn,jdoubleArray args){
    JNIEnv *e=g->env;
    int len=(*e)->GetArrayLength(e,args);
    jdouble data[16];JSValue argv[16];
    if(len>16){fail(e,"Bad input length");return 0;}
    (*e)->GetDoubleArrayRegion(e,args,0,len,data);
    for(int i=0;i<len;i++)argv[i]=JS_NewFloat64(g->ctx,data[i]);
    JSValue r=JS_Call(g->ctx,fn,JS_UNDEFINED,len,argv);
    for(int i=0;i<len;i++)JS_FreeValue(g->ctx,argv[i]);
    int ok=check(g,r);
    JS_FreeValue(g->ctx,r);
    return ok && jobs(g);
}
JNIEXPORT jlong JNICALL JNI(nativeOpen)(JNIEnv *e,jobject obj,jobject assets,jdoubleArray config){
    LOG("Opening %s (%s)",glGetString(GL_RENDERER),glGetString(GL_VERSION));
    Game *game=calloc(1,sizeof(*game));
    if(!game || !(game->rt=JS_NewRuntime()) || !(game->ctx=JS_NewContext(game->rt))){
        drop(game);fail(e,"Could not initialize the ride");return 0;
    }
    game->tick=game->input=game->resize=JS_UNDEFINED;
    game->env=e;game->self=obj;
    game->upload=(*e)->GetMethodID(e,(*e)->GetObjectClass(e,obj),"upload","(I)V");
    if(!game->upload){drop(game);return 0;}
    JSContext *ctx=game->ctx;
    JS_SetContextOpaque(ctx,game);
    JS_SetMemoryLimit(game->rt,224*1024*1024);
    JS_SetMaxStackSize(game->rt,512*1024);
    AAssetManager *am=AAssetManager_fromJava(e,assets);
    AAsset *script=AAssetManager_open(am,"mobile.js",AASSET_MODE_BUFFER);
    if(!script){fail(e,"Missing game scripts");drop(game);return 0;}
    size_t n=AAsset_getLength(script);
    char *src=malloc(n+1);
    if(!src||AAsset_read(script,src,n)!=(int)n){
        free(src);AAsset_close(script);fail(e,"Incomplete game scripts");drop(game);return 0;
    }
    AAsset_close(script);src[n]=0;
    JSValue root=JS_GetGlobalObject(ctx);
    globals(game,root);
    JSValue result=JS_Eval(ctx,src,n,"mobile.js",JS_EVAL_TYPE_GLOBAL);
    free(src);
    int ok=check(game,result);
    JS_FreeValue(ctx,result);
    if(ok){
        game->tick=JS_GetPropertyStr(ctx,root,"nativeTick");
        game->input=JS_GetPropertyStr(ctx,root,"nativeInput");
        game->resize=JS_GetPropertyStr(ctx,root,"nativeResize");
        ok=invoke(game,game->resize,config);
    }
    JS_FreeValue(ctx,root);
    if(!ok){drop(game);return 0;}
    LOG("Loaded game scripts");
    return (jlong)(uintptr_t)game;
}
JNIEXPORT void JNICALL JNI(nativeSend)(JNIEnv *e,jobject obj,jlong handle,jboolean resize,jdoubleArray data){
    Game *g=(Game*)(uintptr_t)handle;
    if(!g)return;
    g->env=e;g->self=obj;
    invoke(g,resize?g->resize:g->input,data);
}
JNIEXPORT jfloatArray JNICALL JNI(nativeFrame)(JNIEnv *e,jobject obj,jlong handle,jdouble t,jdouble video){
    Game *g=(Game*)(uintptr_t)handle;
    if(!g)return NULL;
    g->env=e;g->self=obj;
    JSContext *ctx=g->ctx;
    JSValue a[2]={JS_NewFloat64(ctx,t),JS_NewFloat64(ctx,video)};
    JSValue packet=JS_Call(ctx,g->tick,JS_UNDEFINED,2,a);
    JS_FreeValue(ctx,a[0]);JS_FreeValue(ctx,a[1]);
    if(!check(g,packet))return NULL;
    size_t size,unit;
    float *data=(float*)typed(ctx,packet,&size,&unit);
    jfloatArray result=NULL;
    if(!data)check(g,JS_EXCEPTION);
    else if(unit!=4||size>524288)fail(e,"Unexpected frame size");
    else{
        result=(*e)->NewFloatArray(e,size/4);
        if(result)(*e)->SetFloatArrayRegion(e,result,0,size/4,data);
    }
    JS_FreeValue(ctx,packet);
    if(!jobs(g))return NULL;
    return result;
}
