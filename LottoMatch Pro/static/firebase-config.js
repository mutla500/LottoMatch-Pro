const firebaseConfig = {
  apiKey: "AIzaSyCmDLaUjVhy9raURNeuRN_BP0MniVHszZc",
  authDomain: "lottomatch-pro.firebaseapp.com",
  projectId: "lottomatch-pro",
  storageBucket: "lottomatch-pro.firebasestorage.app",
  messagingSenderId: "317082533058",
  appId: "1:317082533058:web:4a341c7f27d68c6f380f5b",
  measurementId: "G-K2HKSL3VM7"
};

firebase.initializeApp(firebaseConfig);

if (firebase.analytics) {
  firebase.analytics();
}
