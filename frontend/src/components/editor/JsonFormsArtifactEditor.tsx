import { JsonForms, withJsonFormsControlProps } from '@jsonforms/react';
import { rankWith, type ControlProps, type UISchemaElement } from '@jsonforms/core';
import { vanillaCells, vanillaRenderers } from '@jsonforms/vanilla-renderers';

interface JsonFormsArtifactEditorProps {
  data: Record<string, unknown>;
  schema: Record<string, unknown>;
  uiSchema: Record<string, unknown>;
  readonly?: boolean;
  onChange: (data: Record<string, unknown>) => void;
}

function StyleSliderBase({ data, handleChange, path, enabled, label }: ControlProps) {
  const numericValue = typeof data === 'number' ? data : Number(data ?? 0);
  const clamped = Math.max(0, Math.min(1, Number.isFinite(numericValue) ? numericValue : 0));

  return (
    <div className="jsonforms-slider">
      <div className="jsonforms-slider-header">
        <label className="form-label">{label}</label>
        <span className="text-mono text-sm">{clamped.toFixed(2)}</span>
      </div>
      <input
        type="range"
        min={0}
        max={1}
        step={0.05}
        value={clamped}
        className="range"
        onChange={(event) => handleChange(path, Number(event.target.value))}
        disabled={!enabled}
      />
    </div>
  );
}

const StyleSliderRenderer = withJsonFormsControlProps(StyleSliderBase);

const sliderRendererEntry = {
  tester: rankWith(
    6,
    (uischema) => {
      if (uischema.type !== 'Control') return false;
      const scope = 'scope' in uischema ? (uischema.scope ?? '') : '';
      return [
        'style_controls/properties/tone',
        'style_controls/properties/diction',
        'style_controls/properties/rhythm',
        'style_controls/properties/narration_distance',
        'style_controls/properties/content_intensity',
      ].some((key) => scope.endsWith(key));
    },
  ),
  renderer: StyleSliderRenderer,
};

export function JsonFormsArtifactEditor({
  data,
  schema,
  uiSchema,
  readonly,
  onChange,
}: JsonFormsArtifactEditorProps) {
  const handleChange = (changed: unknown) => {
    if (changed && typeof changed === 'object' && !Array.isArray(changed)) {
      onChange(changed as Record<string, unknown>);
      return;
    }
    // Guardrail: never coerce malformed/empty JsonForms payloads into {}
    // because that can silently erase visible document truth.
    onChange(data);
  };

  return (
    <div className="jsonforms-shell">
      <JsonForms
        data={data}
        schema={schema}
        uischema={uiSchema as unknown as UISchemaElement}
        cells={vanillaCells}
        renderers={[...vanillaRenderers, sliderRendererEntry]}
        readonly={readonly}
        validationMode="ValidateAndShow"
        onChange={({ data: changed }) => handleChange(changed)}
      />
    </div>
  );
}
