import io
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report


st.set_page_config(page_title="TRAIN Widget", layout="wide")

st.title("TRAIN Widget — Multi-step Model Training")


def read_intensity(file) -> np.ndarray:
    # Try to read with automatic delimiter detection
    try:
        df = pd.read_csv(file, sep=None, engine="python", header=None, skip_blank_lines=True)
    except Exception:
        # Fallback to common separators
        try:
            file.seek(0)
            df = pd.read_csv(file, sep="\t", header=None)
        except Exception:
            file.seek(0)
            df = pd.read_csv(file, sep=",", header=None)

    # choose intensity column: prefer second column if available
    if df.shape[1] >= 2:
        intensity = df.iloc[:, 1].values.astype(float)
    else:
        intensity = df.iloc[:, 0].values.astype(float)

    # normalize
    intensity = (intensity - np.min(intensity)) / (np.max(intensity) - np.min(intensity) + 1e-12)
    return intensity


def align_truncate(arrays):
    # Truncate all arrays to the minimum length
    min_len = min(len(a) for a in arrays)
    return np.array([a[:min_len] for a in arrays])


with st.expander("STEP 1 — Upload training files", expanded=True):
    uploaded = st.file_uploader("Upload one or more training files (CSV, TSV, TXT)", accept_multiple_files=True)

if uploaded:
    st.subheader("Files & labels")
    filenames = [f.name for f in uploaded]

    # Default label suggestion from filename
    default_labels = [fn.split("_")[0].split("-")[0] for fn in filenames]

    labels = []
    cols = st.columns(3)
    for i, fn in enumerate(filenames):
        with cols[i % 3]:
            lbl = st.text_input(f"Label for {fn}", value=default_labels[i], key=f"label_{i}")
            labels.append(lbl)

    if st.button("STEP 2 — Feature Extraction"):
        st.info("Extracting features from uploaded files...")
        arrays = []
        for f in uploaded:
            f.seek(0)
            try:
                arr = read_intensity(io.BytesIO(f.read()))
            except Exception as e:
                st.error(f"Failed to parse {f.name}: {e}")
                arr = None
            if arr is not None:
                arrays.append(arr)

        if len(arrays) < 1:
            st.error("No valid files parsed — please check file format.")
        else:
            X_raw = align_truncate(arrays)
            y = np.array(labels)
            st.session_state['X_raw'] = X_raw
            st.session_state['y'] = y
            st.success(f"Extracted features from {len(arrays)} files (truncated to common length).")

if 'X_raw' in st.session_state:
    st.markdown("---")
    st.subheader("STEP 3 — Apply PCA")
    X_raw = st.session_state['X_raw']
    y = st.session_state['y']

    n_components = st.number_input("PCA components", min_value=1, max_value=min(50, X_raw.shape[1]), value=min(10, X_raw.shape[1]))
    apply_pca = st.button("Run PCA")

    if apply_pca:
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_raw)

        pca = PCA(n_components=n_components)
        X_pca = pca.fit_transform(X_scaled)

        st.session_state['pca'] = pca
        st.session_state['scaler'] = scaler
        st.session_state['X_pca'] = X_pca
        st.success(f"PCA complete — transformed shape: {X_pca.shape}")

if 'X_pca' in st.session_state:
    st.markdown("---")
    st.subheader("STEP 4 — Train Model")
    X_pca = st.session_state['X_pca']
    y = st.session_state['y']

    algo = st.selectbox("Choose algorithm", ["Random Forest", "SVM", "KNN"], index=0)
    test_size = st.slider("Test set fraction", min_value=0.1, max_value=0.5, value=0.2)
    random_state = st.number_input("Random state", value=42)

    if st.button("Train Model"):
        le = LabelEncoder()
        y_enc = le.fit_transform(y)

        X_train, X_test, y_train, y_test = train_test_split(X_pca, y_enc, test_size=test_size, random_state=int(random_state))

        if algo == "Random Forest":
            clf = RandomForestClassifier(n_estimators=100, random_state=int(random_state))
        elif algo == "SVM":
            clf = SVC(probability=True, random_state=int(random_state))
        else:
            clf = KNeighborsClassifier(n_neighbors=3)

        clf.fit(X_train, y_train)

        y_pred = clf.predict(X_test)
        acc = accuracy_score(y_test, y_pred)

        st.session_state['model'] = clf
        st.session_state['label_encoder'] = le
        st.session_state['pca'] = st.session_state.get('pca')
        st.session_state['scaler'] = st.session_state.get('scaler')

        st.success(f"Model trained. Test accuracy: {acc:.3f}")
        st.text("Classification report:")
        st.text(classification_report(y_test, y_pred, target_names=le.classes_))

        # keep model and pca in session_state (they will remain active while Streamlit session lives)
        st.info("Model and PCA stored in `st.session_state['model']` and `st.session_state['pca']`. Not saved to disk or cloud.")

    if 'model' in st.session_state:
        st.markdown("---")
        st.subheader("STEP 5 — Model In-Memory")
        st.write("Saved objects in session state:")
        st.write(list(k for k in st.session_state.keys() if k in ['model', 'pca', 'scaler', 'label_encoder', 'X_raw', 'X_pca', 'y']))

        # Quick predict UI
        st.markdown("**Quick predict on uploaded files (uses stored scaler + pca + model)**")
        if st.button("Run quick prediction on training files"):
            scaler = st.session_state.get('scaler')
            pca = st.session_state.get('pca')
            model = st.session_state.get('model')
            le = st.session_state.get('label_encoder')

            X_scaled = scaler.transform(st.session_state['X_raw'])
            X_pca = pca.transform(X_scaled)
            preds = model.predict(X_pca)
            preds_labels = le.inverse_transform(preds)
            st.write(pd.DataFrame({"file": filenames, "predicted_label": preds_labels}))
