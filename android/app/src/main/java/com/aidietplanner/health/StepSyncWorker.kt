package com.aidietplanner.health

import android.content.Context
import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.StepsRecord
import androidx.health.connect.client.request.AggregateRequest
import androidx.health.connect.client.time.TimeRangeFilter
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

class StepSyncWorker(
    appContext: Context,
    workerParams: WorkerParameters
) : CoroutineWorker(appContext, workerParams) {

    companion object {
        private const val BACKEND_URL =
            "http://192.168.0.104:8000"

        private const val PROVIDER_PACKAGE =
            "com.google.android.apps.healthdata"
    }

    override suspend fun doWork(): Result {
        return try {
            syncSteps()
            Result.success()
        } catch (error: Exception) {
            error.printStackTrace()

            Result.retry()
        }
    }

    private suspend fun syncSteps() =
        withContext(Dispatchers.IO) {

            /*
             * -----------------------------------------------------
             * 1. Check saved login token
             * -----------------------------------------------------
             */

            val preferences =
                applicationContext.getSharedPreferences(
                    "ai_diet_planner",
                    Context.MODE_PRIVATE
                )

            val token =
                preferences.getString(
                    "access_token",
                    null
                )

            if (token.isNullOrBlank()) {
                return@withContext
            }

            /*
             * -----------------------------------------------------
             * 2. Connect to Health Connect
             * -----------------------------------------------------
             */

            val healthConnectClient =
                HealthConnectClient.getOrCreate(
                    applicationContext
                )

            val stepsPermission =
                HealthPermission.getReadPermission(
                    StepsRecord::class
                )

            val grantedPermissions =
                healthConnectClient
                    .permissionController
                    .getGrantedPermissions()

            if (!grantedPermissions.contains(stepsPermission)) {
                return@withContext
            }

            /*
             * -----------------------------------------------------
             * 3. Read today's steps
             * -----------------------------------------------------
             */

            val zoneId =
                ZoneId.systemDefault()

            val startOfDay =
                LocalDate
                    .now(zoneId)
                    .atStartOfDay(zoneId)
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

            val steps =
                response[
                    StepsRecord.COUNT_TOTAL
                ] ?: 0L

            /*
             * -----------------------------------------------------
             * 4. Send steps to FastAPI
             * -----------------------------------------------------
             */

            val today =
                LocalDate
                    .now(zoneId)
                    .toString()

            val url =
                URL(
                    "$BACKEND_URL/api/activity/steps"
                )

            val connection =
                url.openConnection()
                        as HttpURLConnection

            try {
                connection.requestMethod = "POST"

                connection.connectTimeout = 10_000
                connection.readTimeout = 10_000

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

                connection.doOutput = true

                val body =
                    JSONObject().apply {
                        put(
                            "activity_date",
                            today
                        )

                        put(
                            "steps",
                            steps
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

                if (responseCode !in 200..299) {
                    throw Exception(
                        "Step sync failed: HTTP $responseCode"
                    )
                }

            } finally {
                connection.disconnect()
            }
        }
}