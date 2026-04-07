export type RootStackParamList = {
  Login: undefined;
  Chatbot: undefined;
  UploadDocs: undefined;
  ViewLogs: undefined;
  ViewDocs: undefined;
  ModifyPasswords: undefined;
};

export type ScreenNames = keyof RootStackParamList;
