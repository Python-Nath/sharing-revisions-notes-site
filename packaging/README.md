# Distribution autonome

Installe `requirements.txt`, Waitress et le compilateur choisi. Depuis la racine, lance `sh packaging/build.sh pyinstaller` ou `sh packaging/build.sh nuitka`, puis `sh packaging/smoke.sh dist/NOM_DU_BINAIRE`. Le workflow GitHub publie les deux archives Linux x86-64 sur un tag `v*` quand les tests passent.
