import { expect } from '@playwright/test';
import { test } from '@jupyterlab/galata/lib/fixtures';
import type { IJupyterLabPageFixture } from '@jupyterlab/galata/lib/jupyterlabpage';

const notebookName = 'file-types.ipynb';
const scriptName = 'file-types.py';
const textFileName = 'file-types.txt';

/**
 * Open the context menu of a tab of the main area and return the labels of
 * its items.
 */
async function getTabContextMenuLabels(
  page: IJupyterLabPageFixture,
  tabName: string,
): Promise<string[]> {
  await page.activity.getTabLocator(tabName).click({ button: 'right' });
  const menu = page.locator('.lm-Menu').last();
  await expect(menu).toBeVisible();
  const labels = await menu.locator('.lm-Menu-itemLabel').allInnerTexts();
  await page.keyboard.press('Escape');
  return labels;
}

test.describe('Jupytext File Type Tests', () => {
  test('The catch-all excludes literal extensions regardless of case', async ({
    page,
  }) => {
    const matches = await page.evaluate(() => {
      const registry = window.jupyterapp.docRegistry;
      const registration = registry.addFileType({
        name: 'custom-extension',
        extensions: ['.A+b-2[Z]'],
      });
      try {
        const paths = [
          'dir/file.a+B-2[z]',
          'dir/file.a+B-2[z].other',
          'dir/file.aaab-2z',
          'dir/fileXa+B-2[z]',
        ];
        return paths.map((path) =>
          registry
            .getFileTypesForPath(path)
            .some((type) => type.name === 'jupytext-notebook-file'),
        );
      } finally {
        registration.dispose();
      }
    });
    expect(matches).toEqual([false, true, true, true]);
  });

  test('Notebook commands are named after the notebook file type', async ({
    page,
  }) => {
    await page.notebook.createNew(notebookName, { kernel: 'python3' });

    const labels = await getTabContextMenuLabels(page, notebookName);

    expect(labels).toContain('Rename Notebook…');
    expect(labels.filter((label) => label.includes('default'))).toEqual([]);
  });

  test('Text file commands are not named after the default file type', async ({
    page,
    tmpPath,
  }) => {
    await page.contents.uploadContent(
      'Some text\n',
      'text',
      `${tmpPath}/${textFileName}`,
    );
    await page.filebrowser.refresh();
    await page.filebrowser.open(textFileName);

    const labels = await getTabContextMenuLabels(page, textFileName);

    expect(labels.filter((label) => label.includes('default'))).toEqual([]);
  });

  test('Scripts keep the icon of their language in the file browser', async ({
    page,
    tmpPath,
  }) => {
    await page.contents.uploadContent(
      '1 + 1\n',
      'text',
      `${tmpPath}/${scriptName}`,
    );
    await page.filebrowser.refresh();

    const item = page
      .getByRole('region', { name: 'File Browser Section' })
      .getByRole('listitem', { name: new RegExp(`^Name: ${scriptName}`) });

    await expect(
      item.locator('.jp-DirListing-itemIcon [data-icon]'),
    ).toHaveAttribute('data-icon', 'ui-components:python');
  });
});
