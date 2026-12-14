import { randomUUID } from 'node:crypto';

export const priorities = ['low', 'medium', 'high'] as const;
export type Priority = typeof priorities[number];
export type Todo = {
  id: string;
  title: string;
  done: boolean;
  priority: Priority;
};
export type NewTodo = Pick<Todo, 'title' | 'priority'>;
export type TodoPatch = Partial<Pick<Todo, 'title' | 'done' | 'priority'>>;

export class InputError extends Error {}

const isObject = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);

const isPriority = (value: unknown): value is Priority =>
  typeof value === 'string' && priorities.some(priority => priority === value);

const validTitle = (value: unknown): value is string =>
  typeof value === 'string' && value.trim().length > 0 && value.trim().length <= 100;

export function parseCreate(value: unknown): NewTodo {
  if (!isObject(value) || !validTitle(value.title)) {
    throw new InputError('title must be a nonempty string of at most 100 characters');
  }
  if (value.priority !== undefined && !isPriority(value.priority)) {
    throw new InputError('priority must be low, medium or high');
  }
  return { title: value.title.trim(), priority: value.priority === undefined ? 'medium' : value.priority as Priority };
}

export function parsePatch(value: unknown): TodoPatch {
  if (!isObject(value) || Object.keys(value).length === 0) {
    throw new InputError('patch must be a nonempty object');
  }
  const allowed = new Set(['title', 'done', 'priority']);
  if (Object.keys(value).some(key => !allowed.has(key))) {
    throw new InputError('unknown patch field');
  }
  if ('title' in value && !validTitle(value.title)) {
    throw new InputError('invalid title');
  }
  if ('done' in value && typeof value.done !== 'boolean') {
    throw new InputError('done must be boolean');
  }
  if ('priority' in value && !isPriority(value.priority)) {
    throw new InputError('invalid priority');
  }
  const patch: TodoPatch = {};
  if (typeof value.title === 'string') patch.title = value.title.trim();
  if (typeof value.done === 'boolean') patch.done = value.done;
  if (isPriority(value.priority)) patch.priority = value.priority;
  return patch;
}

export class TodoStore {
  private readonly items = new Map<string, Todo>();

  list(): Todo[] {
    const rank: Record<Priority, number> = { high: 0, medium: 1, low: 2 };
    return [...this.items.values()]
      .sort((a, b) => rank[a.priority] - rank[b.priority])
      .map(item => ({ ...item }));
  }

  get(id: string): Todo | undefined {
    const found = this.items.get(id);
    return found ? { ...found } : undefined;
  }

  create(input: NewTodo): Todo {
    const todo: Todo = { id: randomUUID(), title: input.title, done: false, priority: input.priority };
    this.items.set(todo.id, todo);
    return { ...todo };
  }

  update(id: string, patch: TodoPatch): Todo | undefined {
    const previous = this.items.get(id);
    if (!previous) return undefined;
    const updated = { ...previous, ...patch };
    this.items.set(id, updated);
    return { ...updated };
  }

  delete(id: string): boolean {
    return this.items.delete(id);
  }
}
