// Dados do app web do Painel Aquarela no Firebase.
// Enquanto apiKey estiver vazio, o painel abre em MODO DEMONSTRAÇÃO:
// os dados ficam só no navegador de quem está testando (nada vai para a nuvem).
// Para usar de verdade, crie um projeto Firebase SÓ da Aquarela (não reaproveite o da Rotina BIN)
// e cole aqui os valores de "Configurações do projeto → Seus apps → app Web".
// Estes valores podem ficar públicos: quem protege os dados são as regras em firestore.rules.
export const firebaseConfig = {
  apiKey: "",
  authDomain: "",
  projectId: "",
  storageBucket: "",
  messagingSenderId: "",
  appId: ""
};
