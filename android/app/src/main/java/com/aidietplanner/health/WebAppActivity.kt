package com.aidietplanner.health

import android.annotation.SuppressLint
import android.graphics.Bitmap
import android.os.Bundle
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast

import androidx.activity.ComponentActivity

class WebAppActivity : ComponentActivity() {

    private val webAppUrl =
        "http://192.168.0.104:5173"

    private lateinit var webView: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(
        savedInstanceState: Bundle?
    ) {
        super.onCreate(savedInstanceState)

        webView = WebView(this)

        webView.settings.apply {

            javaScriptEnabled = true

            domStorageEnabled = true

            databaseEnabled = true

            allowFileAccess = true

            allowContentAccess = true

            loadsImagesAutomatically = true

            javaScriptCanOpenWindowsAutomatically = true

            setSupportMultipleWindows(false)

            /*
             * IMPORTANT:
             * Let the React website use the real
             * phone width instead of a desktop viewport.
             */
            useWideViewPort = false

            loadWithOverviewMode = false

            builtInZoomControls = false

            displayZoomControls = false

            textZoom = 100
        }

        webView.webViewClient =
            object : WebViewClient() {

                override fun onPageStarted(
                    view: WebView?,
                    url: String?,
                    favicon: Bitmap?
                ) {
                    super.onPageStarted(
                        view,
                        url,
                        favicon
                    )
                }

                override fun onPageFinished(
                    view: WebView?,
                    url: String?
                ) {
                    super.onPageFinished(
                        view,
                        url
                    )

                    /*
                     * Add mobile viewport to the existing
                     * React page without changing the
                     * actual web project.
                     */

                    view?.evaluateJavascript(
                        """
                        (function() {

                            var viewport =
                                document.querySelector(
                                    'meta[name="viewport"]'
                                );

                            if (!viewport) {

                                viewport =
                                    document.createElement(
                                        'meta'
                                    );

                                viewport.name =
                                    'viewport';

                                document.head.appendChild(
                                    viewport
                                );
                            }

                            viewport.content =
                                'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no';

                        })();
                        """.trimIndent(),
                        null
                    )
                }

                override fun shouldOverrideUrlLoading(
                    view: WebView?,
                    request: WebResourceRequest?
                ): Boolean {

                    return false
                }

                override fun onReceivedError(
                    view: WebView?,
                    request: WebResourceRequest?,
                    error: WebResourceError?
                ) {
                    super.onReceivedError(
                        view,
                        request,
                        error
                    )

                    if (
                        request?.isForMainFrame == true
                    ) {

                        Toast.makeText(
                            this@WebAppActivity,
                            "Unable to connect to AI Diet Planner",
                            Toast.LENGTH_LONG
                        ).show()
                    }
                }
            }

        webView.webChromeClient =
            WebChromeClient()

        webView.loadUrl(
            webAppUrl
        )

        setContentView(
            webView
        )
    }

    @Deprecated(
        "Use OnBackPressedDispatcher in newer Android APIs"
    )
    override fun onBackPressed() {

        if (webView.canGoBack()) {

            webView.goBack()

        } else {

            super.onBackPressed()
        }
    }

    override fun onDestroy() {

        webView.stopLoading()

        webView.destroy()

        super.onDestroy()
    }
}