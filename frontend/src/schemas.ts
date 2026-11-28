import { z } from "zod";
export const ParityRespSchema = z.object({ gate: z.enum(["PASS", "FAIL"]), results: z.array(z.object({ partition_key: z.string(), row_delta: z.number(), sum_delta: z.number(), status: z.enum(["PARITY_OK", "ROW_COUNT_DRIFT", "SUM_DRIFT"]) })), latency_ms: z.number() });
