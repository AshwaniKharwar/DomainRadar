/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: "no-circular",
      severity: "error",
      comment: "Circular dependencies are forbidden across src/.",
      from: { path: "^src" },
      to: { circular: true },
    },
    {
      name: "features-isolation",
      severity: "error",
      comment:
        "A feature folder may only import from its own folder, src/components/ui, or src/lib.",
      from: { path: "^src/features/([^/]+)/" },
      to: {
        path: "^src/",
        pathNot: ["^src/features/$1/", "^src/components/ui/", "^src/lib/"],
      },
    },
    {
      name: "lib-stays-independent-of-features-and-app",
      severity: "error",
      comment: "src/lib must not depend on src/features or src/app.",
      from: { path: "^src/lib/" },
      to: { path: "^src/(features|app)/" },
    },
    {
      name: "ui-primitives-stay-pure",
      severity: "error",
      comment: "src/components/ui must not depend on src/features or src/app.",
      from: { path: "^src/components/ui/" },
      to: { path: "^src/(features|app)/" },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    tsPreCompilationDeps: true,
    tsConfig: { fileName: "tsconfig.json" },
    enhancedResolveOptions: {
      exportsFields: ["exports"],
      conditionNames: ["import", "require", "node", "default"],
    },
  },
};
