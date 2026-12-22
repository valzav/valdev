// Vitest reporter for test-audit: one record for each test file, with the
// time of each phase in milliseconds. The built-in JSON reporter gives a
// file only the time of its test bodies, so it hides the cost of imports.
//
//   <vitest command> run --reporter=<path to this file>
//
// The records go to TEST_AUDIT_OUT, or to .local/test-audit/file-times.json
// under the directory of the run. The phases come from Vitest's
// TestModule.diagnostic(): importMs is its collectDuration, the import of the
// test file with everything that it imports.
import { mkdirSync, writeFileSync } from 'node:fs'
import path from 'node:path'

export default class FileTimes {
  onTestRunEnd(testModules) {
    const cwd = process.cwd()
    const files = testModules.map((module) => {
      const d = module.diagnostic()
      return {
        file: path.relative(cwd, module.moduleId),
        project: module.project.name,
        state: module.state(),
        tests: [...module.children.allTests()].length,
        importMs: Math.round(d.collectDuration),
        setupMs: Math.round(d.setupDuration),
        environmentMs: Math.round(d.environmentSetupDuration),
        prepareMs: Math.round(d.prepareDuration),
        testsMs: Math.round(d.duration),
      }
    })

    const out = path.resolve(cwd, process.env.TEST_AUDIT_OUT ?? '.local/test-audit/file-times.json')
    mkdirSync(path.dirname(out), { recursive: true })
    writeFileSync(out, JSON.stringify(files, null, 2) + '\n')

    const sum = (key) => files.reduce((total, file) => total + file[key], 0)
    const seconds = (key) => `${(sum(key) / 1000).toFixed(1)} s`
    console.log(
      [
        `test-audit: ${files.length} files, ${sum('tests')} tests, records in ${out}`,
        `test-audit: summed over files: import ${seconds('importMs')}, setup ${seconds('setupMs')}, ` +
          `environment ${seconds('environmentMs')}, prepare ${seconds('prepareMs')}, tests ${seconds('testsMs')}`,
      ].join('\n')
    )
  }
}
