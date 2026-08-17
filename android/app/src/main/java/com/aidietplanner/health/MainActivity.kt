package com.aidietplanner.health

import android.content.Context
import android.os.Bundle

import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.TextButton
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.sp
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.DirectionsWalk
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Logout
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp

import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.contracts.HealthPermissionsRequestContract
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.StepsRecord
import androidx.health.connect.client.request.AggregateRequest
import androidx.health.connect.client.time.TimeRangeFilter

import androidx.lifecycle.lifecycleScope

import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager

import java.util.concurrent.TimeUnit

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

import org.json.JSONObject

import java.net.HttpURLConnection
import java.net.URL
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId


class MainActivity : ComponentActivity() {

    /*
     * =========================================================
     * BACKEND
     * =========================================================
     */

    private val backendUrl =
        "http://192.168.0.104:8000"


    /*
     * =========================================================
     * HEALTH CONNECT
     * =========================================================
     */

    private lateinit var healthConnectClient:
            HealthConnectClient

    private val providerPackageName =
        "com.google.android.apps.healthdata"

    private val stepsPermission =
        HealthPermission.getReadPermission(
            StepsRecord::class
        )


    /*
     * =========================================================
     * UI STATE
     * =========================================================
     */

    private var username by mutableStateOf("")

    private var password by mutableStateOf("")

    private var loggedIn by mutableStateOf(false)

    private var steps by mutableStateOf<Long?>(null)

    private var status by mutableStateOf(
        "Login to connect your AI Diet Planner account."
    )

    private var loading by mutableStateOf(false)


    /*
     * =========================================================
     * HEALTH CONNECT PERMISSION
     * =========================================================
     */

    private val permissionLauncher =
        registerForActivityResult(

            HealthPermissionsRequestContract(
                providerPackageName
            )

        ) { grantedPermissions ->

            if (
                grantedPermissions.contains(
                    stepsPermission
                )
            ) {

                status =
                    "Steps permission granted."

                readTodaySteps()

            } else {

                status =
                    "Steps permission was not granted."
            }
        }


    /*
     * =========================================================
     * BACKGROUND STEP SYNC
     * =========================================================
     *
     * This creates:
     *
     * 1. Immediate one-time sync
     * 2. Automatic periodic sync
     *
     * The immediate sync is useful for testing.
     */

    private fun scheduleStepSync() {

        val constraints =
            Constraints.Builder()
                .setRequiredNetworkType(
                    NetworkType.CONNECTED
                )
                .build()


        /*
         * ---------------------------------------------------------
         * IMMEDIATE SYNC
         * ---------------------------------------------------------
         */

        val immediateSync =
            OneTimeWorkRequestBuilder<StepSyncWorker>()
                .setConstraints(
                    constraints
                )
                .build()

        WorkManager
            .getInstance(
                applicationContext
            )
            .enqueueUniqueWork(
                "health_connect_step_sync_now",
                ExistingWorkPolicy.REPLACE,
                immediateSync
            )


        /*
         * ---------------------------------------------------------
         * AUTOMATIC PERIODIC SYNC
         * ---------------------------------------------------------
         *
         * 15 minutes is the minimum periodic interval.
         * Android controls the exact execution time.
         */

        val periodicSync =
            PeriodicWorkRequestBuilder<StepSyncWorker>(
                15,
                TimeUnit.MINUTES
            )
                .setConstraints(
                    constraints
                )
                .build()

        WorkManager
            .getInstance(
                applicationContext
            )
            .enqueueUniquePeriodicWork(
                "health_connect_step_sync",
                ExistingPeriodicWorkPolicy.KEEP,
                periodicSync
            )
    }


    /*
     * =========================================================
     * ACTIVITY CREATED
     * =========================================================
     */

    override fun onCreate(
        savedInstanceState: Bundle?
    ) {

        super.onCreate(
            savedInstanceState
        )


        healthConnectClient =
            HealthConnectClient.getOrCreate(
                this
            )


        /*
         * Restore login state.
         */

        loggedIn =
            getSavedToken() != null


        /*
         * If already logged in,
         * make sure background sync is scheduled.
         */

        if (loggedIn) {

            scheduleStepSync()
        }


        setContent {

            MaterialTheme {

                Surface(
                    modifier =
                        Modifier.fillMaxSize()
                ) {

                    if (loggedIn) {

                        StepsScreen(

                            steps = steps,

                            status = status,

                            loading = loading,

                            onConnect = {

                                connectHealthConnect()
                            },

                            onRefresh = {

                                readTodaySteps()
                            },

                            onLogout = {

                                logout()
                            }
                        )

                    } else {

                        LoginScreen(

                            username = username,

                            password = password,

                            loading = loading,

                            status = status,

                            onUsernameChange = {

                                username = it
                            },

                            onPasswordChange = {

                                password = it
                            },

                            onLogin = {

                                login()
                            }
                        )
                    }
                }
            }
        }
    }


    /*
     * =========================================================
     * LOGIN
     * =========================================================
     */

    private fun login() {

        if (
            username
                .trim()
                .isEmpty()
        ) {

            status =
                "Enter your username."

            return
        }


        if (
            password.isEmpty()
        ) {

            status =
                "Enter your password."

            return
        }


        loading = true

        status =
            "Signing in..."


        lifecycleScope.launch {

            try {

                val token =
                    loginToBackend(

                        username.trim(),

                        password
                    )


                /*
                 * Save JWT first.
                 */

                saveToken(token)


                /*
                 * Login state.
                 */

                loggedIn = true


                /*
                 * Start background step sync.
                 */

                scheduleStepSync()


                password = ""


                status =
                    "Login successful. Connecting Health Connect..."


                connectHealthConnect()

            } catch (
                error: Exception
            ) {

                status =
                    "Login failed:\n\n" +
                            (
                                    error.message
                                        ?: error
                                            .javaClass
                                            .simpleName
                                    )

            } finally {

                loading = false
            }
        }
    }


    /*
     * =========================================================
     * BACKEND LOGIN REQUEST
     * =========================================================
     */

    private suspend fun loginToBackend(
        username: String,
        password: String
    ): String =
        withContext(
            Dispatchers.IO
        ) {

            val url =
                URL(
                    "$backendUrl/api/auth/login"
                )


            val connection =
                url.openConnection()
                        as HttpURLConnection


            try {

                connection.requestMethod =
                    "POST"


                connection.setRequestProperty(
                    "Content-Type",
                    "application/json"
                )


                connection.setRequestProperty(
                    "Accept",
                    "application/json"
                )


                connection.doOutput =
                    true


                val body =
                    JSONObject().apply {

                        put(
                            "username",
                            username
                        )

                        put(
                            "password",
                            password
                        )

                    }.toString()


                connection.outputStream.use { output ->

                    output.write(
                        body.toByteArray(
                            Charsets.UTF_8
                        )
                    )
                }


                val responseCode =
                    connection.responseCode


                val responseText =

                    if (
                        responseCode in 200..299
                    ) {

                        connection
                            .inputStream
                            .bufferedReader()
                            .use {
                                it.readText()
                            }

                    } else {

                        connection
                            .errorStream
                            ?.bufferedReader()
                            ?.use {
                                it.readText()
                            }
                            ?: "HTTP $responseCode"
                    }


                if (
                    responseCode !in 200..299
                ) {

                    throw Exception(
                        extractErrorMessage(
                            responseText,
                            responseCode
                        )
                    )
                }


                val json =
                    JSONObject(
                        responseText
                    )


                val token =
                    json.optString(
                        "access_token"
                    )


                if (
                    token.isBlank()
                ) {

                    throw Exception(
                        "Backend did not return access_token."
                    )
                }


                token

            } finally {

                connection.disconnect()
            }
        }


    /*
     * =========================================================
     * HEALTH CONNECT
     * =========================================================
     */

    private fun connectHealthConnect() {

        lifecycleScope.launch {

            try {

                val grantedPermissions =
                    healthConnectClient
                        .permissionController
                        .getGrantedPermissions()


                if (
                    grantedPermissions.contains(
                        stepsPermission
                    )
                ) {

                    status =
                        "Steps permission already granted."


                    readTodaySteps()


                    return@launch
                }


                status =
                    "Opening Health Connect permission screen..."


                permissionLauncher.launch(

                    setOf(
                        stepsPermission
                    )
                )

            } catch (
                error: Exception
            ) {

                status =
                    "Health Connect error:\n\n" +
                            (
                                    error.message
                                        ?: error
                                            .javaClass
                                            .simpleName
                                    )
            }
        }
    }


    /*
     * =========================================================
     * READ TODAY'S STEPS
     * =========================================================
     */

    private fun readTodaySteps() {

        lifecycleScope.launch {

            loading = true

            status =
                "Reading today's steps..."


            try {

                val zoneId =
                    ZoneId.systemDefault()


                val startOfDay =
                    LocalDate
                        .now(zoneId)
                        .atStartOfDay(
                            zoneId
                        )
                        .toInstant()


                val now =
                    Instant.now()


                val response =
                    healthConnectClient.aggregate(

                        AggregateRequest(

                            metrics =
                                setOf(
                                    StepsRecord.COUNT_TOTAL
                                ),

                            timeRangeFilter =
                                TimeRangeFilter.between(

                                    startOfDay,

                                    now
                                )
                        )
                    )


                steps =
                    response[
                        StepsRecord.COUNT_TOTAL
                    ] ?: 0L


                status =
                    "Today's steps loaded successfully."


                /*
                 * Automatically sync the
                 * Health Connect value.
                 */

                syncStepsToBackend(
                    steps ?: 0L
                )

            } catch (
                error: SecurityException
            ) {

                steps = null

                status =
                    "Steps permission is missing."

            } catch (
                error: Exception
            ) {

                status =
                    "Unable to read steps:\n\n" +
                            (
                                    error.message
                                        ?: error
                                            .javaClass
                                            .simpleName
                                    )

            } finally {

                loading = false
            }
        }
    }


    /*
     * =========================================================
     * SYNC STEPS TO FASTAPI
     * =========================================================
     */

    private suspend fun syncStepsToBackend(
        stepCount: Long
    ) =
        withContext(
            Dispatchers.IO
        ) {

            val token =
                getSavedToken()


            if (
                token.isNullOrBlank()
            ) {

                withContext(
                    Dispatchers.Main
                ) {

                    status =
                        "Steps loaded, but account login is missing."
                }

                return@withContext
            }


            val today =
                LocalDate
                    .now(
                        ZoneId.systemDefault()
                    )
                    .toString()


            val url =
                URL(
                    "$backendUrl/api/activity/steps"
                )


            val connection =
                url.openConnection()
                        as HttpURLConnection


            try {

                connection.requestMethod =
                    "POST"


                connection.connectTimeout =
                    10_000

                connection.readTimeout =
                    10_000


                connection.setRequestProperty(
                    "Content-Type",
                    "application/json"
                )


                connection.setRequestProperty(
                    "Accept",
                    "application/json"
                )


                connection.setRequestProperty(
                    "Authorization",
                    "Bearer $token"
                )


                connection.doOutput =
                    true


                val body =
                    JSONObject().apply {

                        put(
                            "activity_date",
                            today
                        )

                        put(
                            "steps",
                            stepCount
                        )

                        put(
                            "source",
                            "health_connect"
                        )

                    }.toString()


                connection.outputStream.use { output ->

                    output.write(
                        body.toByteArray(
                            Charsets.UTF_8
                        )
                    )
                }


                val responseCode =
                    connection.responseCode


                val responseText =

                    if (
                        responseCode in 200..299
                    ) {

                        connection
                            .inputStream
                            .bufferedReader()
                            .use {
                                it.readText()
                            }

                    } else {

                        connection
                            .errorStream
                            ?.bufferedReader()
                            ?.use {
                                it.readText()
                            }
                            ?: "HTTP $responseCode"
                    }


                if (
                    responseCode !in 200..299
                ) {

                    throw Exception(
                        "Step sync failed: " +
                                extractErrorMessage(
                                    responseText,
                                    responseCode
                                )
                    )
                }


                withContext(
                    Dispatchers.Main
                ) {

                    status =
                        "Steps synced successfully to AI Diet Planner."
                }

            } finally {

                connection.disconnect()
            }
        }


    /*
     * =========================================================
     * LOGOUT
     * =========================================================
     */

    private fun logout() {

        getSharedPreferences(
            "ai_diet_planner",
            Context.MODE_PRIVATE
        )
            .edit()
            .remove(
                "access_token"
            )
            .apply()


        loggedIn = false

        steps = null

        username = ""

        password = ""

        status =
            "Logged out."
    }


    /*
     * =========================================================
     * TOKEN STORAGE
     * =========================================================
     */

    private fun saveToken(
        token: String
    ) {

        getSharedPreferences(
            "ai_diet_planner",
            Context.MODE_PRIVATE
        )
            .edit()
            .putString(
                "access_token",
                token
            )
            .apply()
    }


    private fun getSavedToken():
            String? {

        return getSharedPreferences(
            "ai_diet_planner",
            Context.MODE_PRIVATE
        )
            .getString(
                "access_token",
                null
            )
    }


    /*
     * =========================================================
     * ERROR PARSER
     * =========================================================
     */

    private fun extractErrorMessage(
        responseText: String,
        responseCode: Int
    ): String {

        return try {

            val json =
                JSONObject(
                    responseText
                )


            json.optString(
                "detail",
                "HTTP $responseCode"
            )

        } catch (
            ignored: Exception
        ) {

            "HTTP $responseCode"
        }
    }
}


/* =============================================================
   LOGIN UI
   ============================================================= */

@androidx.compose.runtime.Composable
fun LoginScreen(

    username: String,

    password: String,

    loading: Boolean,

    status: String,

    onUsernameChange:
        (String) -> Unit,

    onPasswordChange:
        (String) -> Unit,

    onLogin: () -> Unit

) {

    Column(

        modifier =
            Modifier
                .fillMaxSize()
                .padding(28.dp),

        horizontalAlignment =
            Alignment.CenterHorizontally,

        verticalArrangement =
            Arrangement.Center

    ) {

        Text(

            text =
                "AI Diet Planner",

            style =
                MaterialTheme
                    .typography
                    .headlineMedium
        )


        Spacer(
            modifier =
                Modifier.height(12.dp)
        )


        Text(

            text =
                "Health Connection",

            style =
                MaterialTheme
                    .typography
                    .titleLarge
        )


        Spacer(
            modifier =
                Modifier.height(28.dp)
        )


        OutlinedTextField(

            value =
                username,

            onValueChange =
                onUsernameChange,

            label = {
                Text(
                    "Username"
                )
            },

            singleLine = true,

            modifier =
                Modifier.fillMaxWidth()
        )


        Spacer(
            modifier =
                Modifier.height(12.dp)
        )


        OutlinedTextField(

            value =
                password,

            onValueChange =
                onPasswordChange,

            label = {
                Text(
                    "Password"
                )
            },

            visualTransformation =
                PasswordVisualTransformation(),

            singleLine = true,

            modifier =
                Modifier.fillMaxWidth()
        )


        Spacer(
            modifier =
                Modifier.height(20.dp)
        )


        Text(

            text =
                status,

            style =
                MaterialTheme
                    .typography
                    .bodyMedium
        )


        Spacer(
            modifier =
                Modifier.height(20.dp)
        )


        if (loading) {

            CircularProgressIndicator()

        } else {

            Button(

                onClick =
                    onLogin,

                modifier =
                    Modifier.fillMaxWidth()

            ) {

                Text(
                    "Connect Account"
                )
            }
        }
    }
}


/* =============================================================
   STEPS UI
   ============================================================= */

@androidx.compose.runtime.Composable
fun StepsScreen(

    steps: Long?,

    status: String,

    loading: Boolean,

    onConnect: () -> Unit,

    onRefresh: () -> Unit,

    onLogout: () -> Unit

) {

    val currentSteps =
        steps ?: 0L

    val dailyGoal =
        10000L

    val progress =
        (
                currentSteps
                    .toFloat()
                        / dailyGoal.toFloat()
                )
            .coerceIn(
                0f,
                1f
            )


    Column(

        modifier =
            Modifier
                .fillMaxSize()
                .background(
                    brush =
                        Brush.verticalGradient(
                            colors =
                                listOf(
                                    Color(0xFF071A14),
                                    Color(0xFF0B241C),
                                    Color(0xFF102D23)
                                )
                        )
                )
                .padding(20.dp),

        horizontalAlignment =
            Alignment.CenterHorizontally

    ) {

        /*
         * =====================================================
         * TOP BAR
         * =====================================================
         */

        Column(
            modifier =
                Modifier.fillMaxWidth()
        ) {

            Text(
                text =
                    "AI Diet Planner",

                color =
                    Color.White,

                style =
                    MaterialTheme
                        .typography
                        .headlineMedium
            )

            Spacer(
                modifier =
                    Modifier.height(4.dp)
            )

            Text(
                text =
                    "Your daily activity",

                color =
                    Color.White.copy(
                        alpha = 0.65f
                    ),

                fontSize =
                    15.sp
            )
        }


        Spacer(
            modifier =
                Modifier.height(24.dp)
        )


        /*
         * =====================================================
         * MAIN STEP CARD
         * =====================================================
         */

        Card(

            modifier =
                Modifier.fillMaxWidth(),

            shape =
                RoundedCornerShape(
                    28.dp
                ),

            colors =
                CardDefaults.cardColors(
                    containerColor =
                        Color.White.copy(
                            alpha = 0.09f
                        )
                )

        ) {

            Column(

                modifier =
                    Modifier
                        .fillMaxWidth()
                        .padding(26.dp),

                horizontalAlignment =
                    Alignment.CenterHorizontally

            ) {

                Icon(

                    imageVector =
                        Icons.Default.DirectionsWalk,

                    contentDescription =
                        "Steps",

                    tint =
                        Color(0xFF8FF0C8),

                    modifier =
                        Modifier.height(42.dp)
                )


                Spacer(
                    modifier =
                        Modifier.height(14.dp)
                )


                Text(
                    text =
                        "TODAY'S STEPS",

                    color =
                        Color.White.copy(
                            alpha = 0.65f
                        ),

                    fontSize =
                        13.sp
                )


                Spacer(
                    modifier =
                        Modifier.height(4.dp)
                )


                Text(

                    text =
                        if (
                            steps == null
                        ) {
                            "—"
                        } else {
                            currentSteps.toString()
                        },

                    color =
                        Color.White,

                    fontSize =
                        58.sp,

                    style =
                        MaterialTheme
                            .typography
                            .displayLarge
                )


                Text(

                    text =
                        "steps",

                    color =
                        Color.White.copy(
                            alpha = 0.60f
                        ),

                    fontSize =
                        15.sp
                )


                Spacer(
                    modifier =
                        Modifier.height(24.dp)
                )


                /*
                 * Progress
                 */

                LinearProgressIndicator(

                    progress = {
                        progress
                    },

                    modifier =
                        Modifier
                            .fillMaxWidth()
                            .height(9.dp),

                    color =
                        Color(0xFF8FF0C8),

                    trackColor =
                        Color.White.copy(
                            alpha = 0.12f
                        )
                )


                Spacer(
                    modifier =
                        Modifier.height(10.dp)
                )


                Column(
                    modifier =
                        Modifier.fillMaxWidth()
                ) {

                    Text(

                        text =
                            "$currentSteps / $dailyGoal steps",

                        color =
                            Color.White.copy(
                                alpha = 0.75f
                            ),

                        fontSize =
                            13.sp
                    )


                    Spacer(
                        modifier =
                            Modifier.height(3.dp)
                    )


                    Text(

                        text =
                            when {

                                currentSteps >= dailyGoal ->
                                    "🎉 Daily goal completed!"

                                currentSteps == 0L ->
                                    "Start moving today!"

                                else ->
                                    "${dailyGoal - currentSteps} steps left to reach your goal"

                            },

                        color =
                            Color.White.copy(
                                alpha = 0.55f
                            ),

                        fontSize =
                            12.sp
                    )
                }
            }
        }


        Spacer(
            modifier =
                Modifier.height(18.dp)
        )


        /*
         * =====================================================
         * HEALTH CONNECT STATUS CARD
         * =====================================================
         */

        Card(

            modifier =
                Modifier.fillMaxWidth(),

            shape =
                RoundedCornerShape(
                    22.dp
                ),

            colors =
                CardDefaults.cardColors(
                    containerColor =
                        Color.White.copy(
                            alpha = 0.07f
                        )
                )

        ) {

            Column(

                modifier =
                    Modifier
                        .fillMaxWidth()
                        .padding(20.dp)

            ) {

                Text(

                    text =
                        "Health Connect",

                    color =
                        Color.White,

                    style =
                        MaterialTheme
                            .typography
                            .titleMedium
                )


                Spacer(
                    modifier =
                        Modifier.height(5.dp)
                )


                Text(

                    text =
                        status,

                    color =
                        Color.White.copy(
                            alpha = 0.60f
                        ),

                    fontSize =
                        13.sp
                )
            }
        }


        Spacer(
            modifier =
                Modifier.weight(1f)
        )


        /*
         * =====================================================
         * SYNC BUTTON
         * =====================================================
         */

        if (loading) {

            Card(

                modifier =
                    Modifier.fillMaxWidth(),

                shape =
                    RoundedCornerShape(
                        18.dp
                    ),

                colors =
                    CardDefaults.cardColors(
                        containerColor =
                            Color(0xFF8FF0C8)
                    )

            ) {

                Column(

                    modifier =
                        Modifier
                            .fillMaxWidth()
                            .padding(16.dp),

                    horizontalAlignment =
                        Alignment.CenterHorizontally

                ) {

                    CircularProgressIndicator(

                        modifier =
                            Modifier.height(24.dp),

                        color =
                            Color(0xFF071A14)
                    )


                    Spacer(
                        modifier =
                            Modifier.height(8.dp)
                    )


                    Text(

                        text =
                            "Syncing your steps...",

                        color =
                            Color(0xFF071A14),

                        fontSize =
                            14.sp
                    )
                }
            }

        } else {

            Button(

                onClick = {

                    if (
                        steps == null
                    ) {

                        onConnect()

                    } else {

                        onRefresh()
                    }
                },

                modifier =
                    Modifier
                        .fillMaxWidth()
                        .height(56.dp),

                shape =
                    RoundedCornerShape(
                        18.dp
                    )

            ) {

                Icon(

                    imageVector =
                        if (
                            steps == null
                        ) {

                            Icons.Default.DirectionsWalk

                        } else {

                            Icons.Default.Refresh
                        },

                    contentDescription =
                        null
                )


                Spacer(
                    modifier =
                        Modifier
                            .height(0.dp)
                            .padding(
                                horizontal = 4.dp
                            )
                )


                Text(

                    text =
                        if (
                            steps == null
                        ) {

                            "Connect Health Connect"

                        } else {

                            "Refresh & Sync Steps"
                        }
                )
            }
        }


        Spacer(
            modifier =
                Modifier.height(10.dp)
        )


        /*
         * =====================================================
         * LOGOUT
         * =====================================================
         */

        TextButton(

            onClick =
                onLogout

        ) {

            Icon(

                imageVector =
                    Icons.Default.Logout,

                contentDescription =
                    "Logout",

                tint =
                    Color.White.copy(
                        alpha = 0.55f
                    )
            )


            Spacer(
                modifier =
                    Modifier
                        .height(0.dp)
                        .padding(
                            horizontal = 3.dp
                        )
            )


            Text(

                text =
                    "Logout",

                color =
                    Color.White.copy(
                        alpha = 0.55f
                    )
            )
        }


        Spacer(
            modifier =
                Modifier.height(8.dp)
        )
    }
}
