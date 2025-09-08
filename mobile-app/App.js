--- /dev/null
+++ sutraka-platform/mobile-app/App.js
@@ -0,0 +1,18 @@
+import React from 'react';
+import { StyleSheet, Text, View } from 'react-native';
+import { NavigationContainer } from '@react-navigation/native';
+
+// This is a placeholder for the main app navigation.
+// We will add authentication, profile, and other screens later.
+const MainApp = () => {
+  return (
+    <View style={styles.container}>
+      <Text>Sutraka Mobile App</Text>
+    </View>
+  );
+};
+
+const styles = StyleSheet.create({
+  container: { flex: 1, backgroundColor: '#fff', alignItems: 'center', justifyContent: 'center' },
+});
+
+export default function App() {
+  return <NavigationContainer>{MainApp()}</NavigationContainer>;
+}