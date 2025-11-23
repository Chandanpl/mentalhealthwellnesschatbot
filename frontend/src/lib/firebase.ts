import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";
import { getFirestore } from "firebase/firestore";

const firebaseConfig = {
  apiKey: "firebase_api_key_here",
  authDomain: "auth_domain_here",
  projectId: "projectID_here",
  storageBucket: "storageBucket_here",
  messagingSenderId: "messagingSenderId_here",
  appId: "appId_here",
  measurementId: "measurementId_here"
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);

// You can also export other Firebase services if needed