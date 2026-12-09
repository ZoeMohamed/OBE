import { defineConfig, env } from "prisma/config";
import { DATABASE_URL } from "./config/envConfig"

export default defineConfig({
  schema: "prisma/schema.prisma",
  migrations: {
    path: "prisma/migrations",
  },
  datasource: {
    url: DATABASE_URL,
  },
});





