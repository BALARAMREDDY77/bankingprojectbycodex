export type ApiError = {
  error: {
    code: string;
    message: string;
    correlation_id?: string;
  };
};
