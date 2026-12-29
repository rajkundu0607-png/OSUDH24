package com.osudh24.app;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

public class MainActivity extends Activity {
    private static final int FILE_CHOOSER_REQ = 1001;
    private static final String LIVE_HOST = "osudh24-1030579854300.asia-east1.run.app";
    private static final String LIVE_URL = "https://" + LIVE_HOST + "/?app=android";
    private static final String FALLBACK_URL = "file:///android_asset/osudh24_app.html";

    private FrameLayout rootContainer;
    private WebView webView;
    private ValueCallback<Uri[]> filePathCallback;
    private boolean loadedFallback = false;

    public class StatusBarBridge {
        @JavascriptInterface
        public void setSplashBlue(final boolean blue) {
            runOnUiThread(() -> applyBarColor(blue));
        }
    }

    @SuppressWarnings("deprecation")
    private void applyBarColor(boolean isSplashBlue) {
        int bg = isSplashBlue ? Color.parseColor("#2757bd") : Color.WHITE;
        rootContainer.setBackgroundColor(bg);
        webView.setBackgroundColor(bg);
        Window window = getWindow();
        window.setStatusBarColor(bg);
        window.setNavigationBarColor(bg);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowInsetsController controller = window.getInsetsController();
            if (controller != null) {
                int mask = WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS
                    | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS;
                controller.setSystemBarsAppearance(isSplashBlue ? 0 : mask, mask);
            }
        } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            View decor = window.getDecorView();
            int flags = decor.getSystemUiVisibility();
            if (isSplashBlue) {
                flags &= ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    flags &= ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                }
            } else {
                flags |= View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    flags |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
                }
            }
            decor.setSystemUiVisibility(flags);
        }
    }

    @SuppressWarnings("deprecation")
    private void applySafeInsets(View v, WindowInsets insets) {
        if (v == null || insets == null) return;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            Insets bars = insets.getInsets(
                WindowInsets.Type.statusBars()
                | WindowInsets.Type.displayCutout()
                | WindowInsets.Type.navigationBars()
                | WindowInsets.Type.ime()
            );
            v.setPadding(bars.left, bars.top, bars.right, bars.bottom);
        } else {
            v.setPadding(
                insets.getSystemWindowInsetLeft(),
                insets.getSystemWindowInsetTop(),
                insets.getSystemWindowInsetRight(),
                insets.getSystemWindowInsetBottom()
            );
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (rootContainer != null) {
            rootContainer.requestApplyInsets();
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                WindowInsets wi = rootContainer.getRootWindowInsets();
                if (wi != null) applySafeInsets(rootContainer, wi);
            }
        }
        if (webView != null && !loadedFallback) {
            webView.evaluateJavascript(
                "if (window.__osudhCheckUpdate) window.__osudhCheckUpdate();", null
            );
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus && rootContainer != null) {
            rootContainer.requestApplyInsets();
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                WindowInsets wi = rootContainer.getRootWindowInsets();
                if (wi != null) applySafeInsets(rootContainer, wi);
            }
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        rootContainer = new FrameLayout(this);
        rootContainer.setBackgroundColor(Color.parseColor("#2757bd"));

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#2757bd"));
        rootContainer.addView(webView, new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT
        ));

        // Properly apply Android 15+ edge-to-edge safe-area insets (status bar, cutout, gesture nav, keyboard)
        rootContainer.setOnApplyWindowInsetsListener((v, insets) -> {
            applySafeInsets(v, insets);
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                return WindowInsets.CONSUMED;
            }
            return insets.consumeSystemWindowInsets();
        });

        setContentView(rootContainer);
        rootContainer.post(() -> {
            rootContainer.requestApplyInsets();
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                WindowInsets wi = rootContainer.getRootWindowInsets();
                if (wi != null) applySafeInsets(rootContainer, wi);
            }
        });
        applyBarColor(true);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setTextZoom(100);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        webView.clearCache(true);
        webView.setVerticalScrollBarEnabled(false);
        webView.setHorizontalScrollBarEnabled(false);
        webView.setScrollBarStyle(View.SCROLLBARS_INSIDE_OVERLAY);
        webView.setOverScrollMode(View.OVER_SCROLL_NEVER);

        webView.addJavascriptInterface(new StatusBarBridge(), "OsudhNative");

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                String scheme = uri.getScheme();
                String host = uri.getHost();
                // Keep internal live-app navigation and offline fallback inside the WebView.
                if ("file".equals(scheme)) {
                    return false;
                }
                if (("https".equals(scheme) || "http".equals(scheme)) && LIVE_HOST.equalsIgnoreCase(host)) {
                    return false;
                }
                if ("tel".equals(scheme) || "mailto".equals(scheme) || "https".equals(scheme) || "http".equals(scheme)) {
                    try {
                        Intent intent = new Intent("tel".equals(scheme) ? Intent.ACTION_DIAL : Intent.ACTION_VIEW, uri);
                        startActivity(intent);
                    } catch (ActivityNotFoundException e) {
                        Toast.makeText(MainActivity.this, "No app found to handle link", Toast.LENGTH_SHORT).show();
                    }
                    return true;
                }
                return false;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                super.onReceivedError(view, request, error);
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && request.isForMainFrame() && !loadedFallback) {
                    loadedFallback = true;
                    view.loadUrl(FALLBACK_URL);
                }
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse errorResponse) {
                super.onReceivedHttpError(view, request, errorResponse);
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                        && request.isForMainFrame()
                        && errorResponse != null
                        && errorResponse.getStatusCode() >= 500
                        && !loadedFallback) {
                    loadedFallback = true;
                    view.loadUrl(FALLBACK_URL);
                }
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                view.evaluateJavascript(
                    "document.documentElement.classList.add('android-apk');", null
                );
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && rootContainer != null) {
                    WindowInsets wi = rootContainer.getRootWindowInsets();
                    if (wi != null) applySafeInsets(rootContainer, wi);
                }
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView wv, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (filePathCallback != null) {
                    filePathCallback.onReceiveValue(null);
                }
                filePathCallback = callback;
                try {
                    Intent intent = params.createIntent();
                    startActivityForResult(intent, FILE_CHOOSER_REQ);
                } catch (ActivityNotFoundException e) {
                    filePathCallback = null;
                    Toast.makeText(MainActivity.this, "Cannot open file chooser", Toast.LENGTH_SHORT).show();
                    return false;
                }
                return true;
            }
        });

        webView.loadUrl(LIVE_URL);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == FILE_CHOOSER_REQ && filePathCallback != null) {
            Uri[] results = WebChromeClient.FileChooserParams.parseResult(resultCode, data);
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        }
        super.onActivityResult(requestCode, resultCode, data);
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
