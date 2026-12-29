# Gradle APK versioning for Mini Store

For Android Gradle projects publishing debug APKs to Mini Store, keep the local release version in the root `local.properties`. Set the patch component to the current date and 24-hour time in GMT (UTC+00:00), in the form `MAJOR.MINOR.YYMMDDHHMM`. For example, `1.0.2612282104` means December 28, 2026 at 21:04 GMT. Preserve the project's chosen major and minor numbers. GMT uses UTC+00:00 year-round.

Keep `local.properties` ignored by Git. Do not change `versionCode` as part of this publishing workflow. Mini Store reads `versionName` from the built APK; it does not generate or increment it. Different APK bytes require a new version, so ensure the chosen timestamp has not already been published.

## Gradle setup

`local.properties` does not automatically override Android `versionName`. A project must explicitly read it. For example, in the app module's Kotlin DSL build file, after the `plugins` block:

```kotlin
val localProperties = java.util.Properties()
val localPropertiesFile = rootProject.file("local.properties")
if (localPropertiesFile.exists()) {
  localPropertiesFile.inputStream().use { localProperties.load(it) }
}
val localDebugVersionName = localProperties.getProperty("versionName")
  ?.takeIf { it.isNotBlank() }

androidComponents {
  onVariants(selector().withBuildType("debug")) { variant ->
    if (localDebugVersionName != null) {
      variant.outputs.forEach { output -> output.versionName.set(localDebugVersionName) }
    }
  }
}
```

Keep the project's existing default `versionName`, signing settings, and `versionCode`. Adjust this example to the project's Android Gradle plugin and intended build variant; it only overrides debug outputs. Other properties in `local.properties`, such as `sdk.dir`, must be preserved.

## Publish

1. Update or add only `versionName` in the root `local.properties`, using the current GMT timestamp. For example, generate the patch with `TZ=GMT date '+%y%m%d%H%M'`. Preserve all other entries.
2. Build the intended APK using the project's normal Gradle task and signing configuration. Confirm the APK's manifest or Gradle output metadata contains the intended version.
3. Publish the freshly built APK using the `mini-store-publish` workflow and check its notification result. Do not publish an older artifact if the build failed.

This convention changes the user-visible version name only. Android's `versionCode` remains governed by the project's existing configuration; platform or distribution requirements for version codes are separate from this convention.
