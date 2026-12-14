# Nakhat V3.4.5 release R8 rules.
-keepattributes Signature,*Annotation*,InnerClasses,EnclosingMethod

# Glide module discovery.
-keep @com.bumptech.glide.annotation.GlideModule class * { *; }
-keep class com.bumptech.glide.GeneratedAppGlideModuleImpl { *; }

# Razorpay callbacks are invoked from the SDK.
-keep class * implements com.razorpay.PaymentResultWithDataListener { *; }

# Optional TLS providers referenced by OkHttp.
-dontwarn org.conscrypt.**
-dontwarn org.bouncycastle.**
-dontwarn org.openjsse.**
