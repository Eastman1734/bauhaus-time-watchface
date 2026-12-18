import java.util.Properties

plugins { id("com.android.application") }

// Release signing: secrets live in keystore.properties (git-ignored) next to settings.gradle.kts
val ks = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "com.bauhaustime.face"
    compileSdk = 35
    defaultConfig { applicationId = "com.bauhaustime.face"; minSdk = 34; targetSdk = 35; versionCode = 8; versionName = "1.0.0" }
    signingConfigs {
        create("release") {
            if (ks.containsKey("storeFile")) {
                storeFile = file(ks["storeFile"] as String)
                storePassword = ks["storePassword"] as String
                keyAlias = ks["keyAlias"] as String
                keyPassword = ks["keyPassword"] as String
            }
        }
    }
    buildTypes {
        release {
            if (ks.containsKey("storeFile")) signingConfig = signingConfigs.getByName("release")
        }
    }
    lint { checkReleaseBuilds = false }
}
